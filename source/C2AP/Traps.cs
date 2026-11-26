using Archipelago.Core.Util;
using DynamicData;
using Serilog;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Net.NetworkInformation;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading.Tasks;
using System.Timers;

namespace C2AP
{
    internal class Traps
    {
        public enum TrapType
        {
            SmallCrash, 
            BigCrash,
            NoLives,
            JetpackControls,
            Chaos,
        }
        public static readonly int NumTrapTypes = Enum.GetNames<TrapType>().Length;
        private static Timer? trapRefresh = null;
        private const int tickRate = 100;
        private static Dictionary<TrapType, (int, int)> trapDuration;
        private static bool stackDuration = false;
        private static Random random = new();

        private static uint crashAddress;
        private const int defaultCrashSize = 0x1000;
        public static int storedLives;
        private static double bigCrashSizeMult = 1.5;
        private static double smallCrashSizeMult = 0.33;

        public static ulong trapsHookSize = 0;

        private static CustomHook jetpackControlsHook = new CustomHook([//"nop"]);
            $"la $t0, 0x{Addresses.InputsAddress + Addresses.CacheOffset:X}",
            "lw $t1, 0($t0)",
            "lw $t2, 0($t0)",
            
            //prepare $t1 for masking
            "srl $t1, $t1, 0x10",
            "nor $t1, $t1, $zero",

            //"unpress" the controls that will be affected
            "lui $t3, 0x6c50", //0x6250",
            "nor $t2, $t2, $t3",

            
            $"andi $t3, $t1, 0x{InputFlag.Circle:X}", //capture the value of circle
            "sll $t3, $t3, 0x9", //shift it to the "down" button
            "or $t2, $t2, $t3", //apply

            $"andi $t3, $t1, 0x{InputFlag.Cross:X}", //capture the value of cross
            "sll $t3, $t3, 0x6", //shift it to the "up" button
            "or $t2, $t2, $t3", //apply
            
            $"andi $t3, $t1, 0x{InputFlag.R1:X}",
            "sll $t3, $t3, 0x9", //shift it to the "up" button
            "or $t2, $t2, $t3", //apply

            $"andi $t3, $t1, 0x{InputFlag.L1:X}",
            "sll $t3, $t3, 0xc", //shift it to the "down" button
            "or $t2, $t2, $t3", //apply

            // handle analog stick here
            $"la $t4, 0x{Addresses.InputsAddress + 0x4 + Addresses.CacheOffset:X}", //analog input address
            $"lw $t5, 0($t4)", 
            "nop",


            "bgez $t5, up_direction_check", // branch if stick is in up direction
            "la $t6, 0xC0000000",
            "subu $t6, $t5, $t6",
            "bgez $t6, press_down", // branch to press down if stick is pushed down at least halfway

            //up direction check
            "up_direction_check:",
            "la $t6, 0x40000000",
            "subu $t6, $t6, $t5",
            "bgez $t6, press_up", // branch to press up if stick is pushed up at least halfway

            

            "nop",
            "beq $zero $zero, reset", //branch to reset
            "nop",

            // press up
            "press_up:",
            $"ori $t1, $t1, 0x{InputFlag.Up:X}",
            "beq $zero $zero, reset", //branch to reset
            "nop",

            // press down
            "press_down:",
            $"ori $t1, $t1, 0x{InputFlag.Down:X}",

            // reset the up/down angle
            "reset:",
            "la $t6, 0x00FFFFFF",
            "and $t5, $t5, $t6",
            "lui $t6, 0x7F00",
            "addu $t5, $t5, $t6",
            "sw $t5, 0($t4)",
            // end of analog stick handling


            $"andi $t3, $t1, 0x{InputFlag.Up:X}",
            "sll $t3, $t3, 0x19", //shift it to the "circle" button
            "or $t2, $t2, $t3", //apply

            $"andi $t3, $t1, 0x{InputFlag.Down:X}",
            "sll $t3, $t3, 0x18", //shift it to the "cross" button
            "or $t2, $t2, $t3", //apply

            //"nop",

            //now compliment and exit
            "nor $t2, $t2, $zero",
            "sw $t2, 0($t0)"
            ]);
        private const ushort chaosScreenXBound = 135;
        private const ushort chaosScreenYBound = 75;
        private static CustomHook chaosHook = new CustomHook([//"nop"]);
            $"la $t0, 0x{Addresses.ScreenXDelta + Addresses.CacheOffset:X}",
            $"la $t1, 0x{Addresses.ScreenX + Addresses.CacheOffset:X}",
            "lw $t2, 0($t0)",
            "lw $t3, 0($t1)",
            "nop",
            "addu $t3, $t3, $t2",
            "sw $t3, 0($t1)",

            $"addiu $t4, $t3, 0x{chaosScreenXBound:X}",
            "blez $t4, flipx",
            $"addiu $t4, $t3, 0x{-chaosScreenXBound:X}",
            "bgez $t4, flipx",
            "nop",
            "beq $zero $zero, movey",


            "flipx:",
            "subu $t2, $zero, $t2",
            "sw $t2, 0($t0)",

            "movey:",

            $"la $t0, 0x{Addresses.ScreenYDelta + Addresses.CacheOffset:X}",
            $"la $t1, 0x{Addresses.ScreenY + Addresses.CacheOffset:X}",
            "lw $t2, 0($t0)",
            "lw $t3, 0($t1)",
            "nop",
            "addu $t3, $t3, $t2",
            "sw $t3, 0($t1)",

            $"addiu $t4, $t3, 0x{chaosScreenYBound:X}",
            "blez $t4, flipy",
            $"addiu $t4, $t3, 0x{-chaosScreenYBound:X}",
            "bgez $t4, flipy",
            "nop",
            "beq $zero $zero, exit",

            "flipy:",
            "subu $t2, $zero, $t2",
            "sw $t2, 0($t0)",

            "exit:",

            ]);
        private static List<uint> chaosOldGool = new();
        private static List<uint> chaosOldGoolIndex = new();
        private static List<Trap> activeTraps = new List<Trap>();
        private class Trap
        {
            public TrapType type;
            public int duration;
            public bool firstTick = true;
            public Trap(TrapType type)
            {
                this.type = type;
                (int, int) duration = trapDuration[type];
                this.duration = random.Next(duration.Item1, duration.Item2);
            }
        }

        public static void Initialize()
        {
            if (trapRefresh == null)
            {
                trapRefresh = new Timer(tickRate);
                trapRefresh.Elapsed += (s, ev) =>
                {
                    ApplyTraps();
                };
            }

            //App.Client.Options.TryGetValue("small_crash_size", out var smallCrashSize);
            //if (smallCrashSize != null)
            //{
            //    Log.Logger.Debug($"option: {smallCrashSize}");
            //}
            //else
            //{
            //    Log.Logger.Debug($"option: null");
            //    return;
            //}
            //App.Client.Options.TryGetValue("big_crash_size", out var bigCrashSize);
            //if (bigCrashSize != null)
            //{
            //    Log.Logger.Debug($"option: {bigCrashSize}");
            //}
            //else
            //{
            //    Log.Logger.Debug($"option: null");
            //    return;
            //}
            //smallCrashSizeMult = Convert.ToInt32(smallCrashSize.ToString()) / 100.0; //default is 33%
            //bigCrashSizeMult = Convert.ToInt32(bigCrashSize.ToString()) / 100.0; //default is 150%

            int trapDurationSetting = Helpers.GetOptionValue("trap_duration_setting");
            if (trapDurationSetting == -1) return;
            stackDuration = trapDurationSetting == 1;

            trapDuration = new Dictionary<TrapType, (int, int)> {
                { TrapType.SmallCrash, (Helpers.GetOptionValue("small_crash_min") * 1000 / tickRate, Helpers.GetOptionValue("small_crash_max") * 1000 / tickRate)},
                { TrapType.BigCrash, (Helpers.GetOptionValue("big_crash_min") * 1000 / tickRate, Helpers.GetOptionValue("big_crash_max") * 1000 / tickRate)},
                { TrapType.NoLives, (Helpers.GetOptionValue("no_lives_min") * 1000 / tickRate, Helpers.GetOptionValue("no_lives_max") * 1000 / tickRate)},
                { TrapType.JetpackControls, (Helpers.GetOptionValue("jetpack_controls_min") * 1000 / tickRate, Helpers.GetOptionValue("jetpack_controls_max") * 1000 / tickRate)},
                { TrapType.Chaos, (20 * 1000 / tickRate, 35 * 1000 / tickRate)},
            };
            //trapDuration = { };
            foreach (TrapType type in Enum.GetValues<TrapType>())
            {
                // If max is lower than min, the duration will just be equal to the max
                if (trapDuration[type].Item2 < trapDuration[type].Item1)
                {
                    trapDuration[type] = (trapDuration[type].Item2, trapDuration[type].Item2);
                }
            }


            //= Convert.ToInt32(trapDurationSeconds.ToString()) * 1000 / tickRate;
            //trapDuration = 100 * 1000 / tickRate;


            crashAddress = CrashObject.FindObjectAddress(0, 0);
            ApplyJetpackControls();
            trapsHookSize = jetpackControlsHook._hookSize;
            ResetJetpackControls();
            ResetCrashSize();

            Log.Logger.Information("Initialized traps");
        }

        public static void AddTrap(TrapType type)
        {
            if (trapRefresh == null) return;
            //if (type == TrapType.BigCrash || type == TrapType.SmallCrash)
            //{
            //    activeTraps.RemoveAll(t => t.type == TrapType.BigCrash || t.type == TrapType.SmallCrash);
            //}
            //else
            //{
            //    //refresh duration if trap already exists
            //    foreach (Trap trap in activeTraps)
            //    {
            //        if (trap.type == type)
            //        {
            //            trap.duration = trapDuration;
            //            return;
            //        }
            //    }
            //}
            Trap newTrap = new(type);
            if (!stackDuration)
            {
                foreach (Trap trap in activeTraps)
                {
                    if (trap.type == type)
                    {
                        newTrap.duration = Math.Max(trap.duration, newTrap.duration);
                        activeTraps.Remove(trap);
                        break;
                    }
                }
            }
            activeTraps.Add(newTrap);
            trapRefresh.AutoReset = true;
            trapRefresh.Enabled = true;
        }
        private static void ApplyTraps()
        {
            if (activeTraps.Count == 0)
            {
                if (trapRefresh == null) return;
                trapRefresh.AutoReset = false;
                trapRefresh.Enabled = false;
                return;
            }
            crashAddress = CrashObject.FindObjectAddress(0, 0);
            //if (crashAddress == 0 || crashAddress == CrashObject.cacheOffset)
            //{
            //    return;
            //}
            uint state = Memory.ReadUInt(crashAddress + 0x1C);
            bool[] wasApplied = new bool[NumTrapTypes];
            
            foreach (Trap trap in activeTraps.ToList())
            {
                if (stackDuration && wasApplied[((int)trap.type)])
                {
                    continue;
                }
                trap.duration--;
                Log.Logger.Verbose($"applying trap {trap.type} with duration {trap.duration}");
                if (trap.duration <= 0)
                {
                    bool removeTrap = true;
                    switch (trap.type)
                    {
                        case TrapType.BigCrash:
                        case TrapType.SmallCrash:
                            if (GetCurrentCrashSize() > defaultCrashSize && state >= 11 && state <= 15) // if crash is big
                            {
                                Memory.Write(crashAddress + 0x64, Memory.ReadInt(crashAddress + 0x64) + 160000);
                            }
                            ResetCrashSize();
                            break;
                        case TrapType.NoLives:
                            removeTrap = ResetNoLives();
                            break;
                        case TrapType.JetpackControls:
                            ResetJetpackControls();
                            break;
                        case TrapType.Chaos:
                            ResetChaos();
                            break;
                    }
                    if (removeTrap)
                        activeTraps.Remove(trap);
                }
                else
                {
                    switch (trap.type)
                    {
                        case TrapType.BigCrash:
                            ApplyCrashSize(bigCrashSizeMult);
                            break;
                        case TrapType.SmallCrash:
                            byte levelid = Memory.ReadByte(Addresses.LevelIdAddress + 0x1);
                            if (levelid == 0x17 || levelid == 0x1D || levelid == 0x22 || levelid == 0x25) { // if in a level where polar is used
                                ApplyCrashSize(1);
                                trap.duration++;
                                continue;
                            }
                            
                            
                            // states 11-15 are the hanging states
                            if (trap.firstTick)
                            {
                                //Log.Information($"State: {state}");
                                if (state >= 11 && state <= 15)
                                {
                                    if (GetCurrentCrashSize() > defaultCrashSize) // if crash is big
                                    {
                                        Memory.Write(crashAddress + 0x64, Memory.ReadInt(crashAddress + 0x64) + 320000);
                                    }
                                    else if (GetCurrentCrashSize() == defaultCrashSize) // if crash is default size
                                    {
                                        Memory.Write(crashAddress + 0x64, Memory.ReadInt(crashAddress + 0x64) + 160000);
                                    }
                                }
                            }
                            ApplyCrashSize(smallCrashSizeMult);
                            break;
                        case TrapType.NoLives:
                            ApplyNoLives();
                            break;
                        case TrapType.JetpackControls:
                            ApplyJetpackControls();
                            break;
                        case TrapType.Chaos:
                            ApplyChaos();
                            break;
                    }
                    trap.firstTick = false;
                    wasApplied[((int)trap.type)] = true;
                    if (trap.type == TrapType.BigCrash) wasApplied[((int)TrapType.SmallCrash)] = true;
                    if (trap.type == TrapType.SmallCrash) wasApplied[((int)TrapType.BigCrash)] = true;


                }
                
            }
        }

        private static int GetCurrentCrashSize()
        {
            if (crashAddress == 0 || crashAddress == CrashObject.cacheOffset)
            {
                return defaultCrashSize;
            }
            return Memory.ReadInt(crashAddress + 0x78);
        }
        private static void ApplyCrashSize(double sizeMult)
        {
            if (crashAddress == 0 || crashAddress == CrashObject.cacheOffset)
            {
                return;
            }
            int newSize = (int)(defaultCrashSize * sizeMult);
            if (Memory.ReadInt(crashAddress + 0x78) != newSize)
            {
                Memory.Write(crashAddress + 0x78, newSize);
                Memory.Write(crashAddress + 0x7C, newSize);
                Memory.Write(crashAddress + 0x80, newSize);
            }
        }
        private static void ResetCrashSize()
        {
            ApplyCrashSize(1);
        }
        private static void ApplyNoLives()
        {
            int lives = Memory.ReadInt(Addresses.LivesGlobalAddress);
            if ((lives > 0 && lives < 4) || storedLives == 0) // written this way to prevent gameover from giving the player many extra lives
            {
                storedLives += lives;
                Memory.Write(Addresses.LivesGlobalAddress, 0);
                if (crashAddress != 0 && crashAddress != CrashObject.cacheOffset)
                {
                    Memory.Write(crashAddress + Addresses.LivesOffset, 0);
                }
            }
        }
        private static bool ResetNoLives()
        {
            byte levelid = Memory.ReadByte(Addresses.LevelIdAddress + 0x1);
            if (levelid == 0x3B)
            {
                return false;
            }
            if (storedLives != 0)
            {
                if (storedLives > 99)
                    storedLives = 99;
                Memory.Write(Addresses.LivesGlobalAddress, storedLives);
                if (crashAddress != 0 && crashAddress != CrashObject.cacheOffset)
                {
                    Memory.Write(crashAddress + Addresses.LivesOffset, storedLives);
                }
                storedLives = 0;
            }
            return true;
        }
        private static void ApplyJetpackControls()
        {
            if (jetpackControlsHook._freeAddress != 0)
            {
                return;
            }
            //Log.Information($"Free add: {BaseHooks.ApItemsHook._hookSize + BaseHooks.ApItemsHook._freeAddress + CrashEvent.sendEvent._hookSize + 0x8 :X}");
            //jetpackControlsHook.InsertHook(0x15A38, BaseHooks.ApItemsHook._hookSize + BaseHooks.ApItemsHook._freeAddress + CrashEvent.sendEvent._hookSize + 0x8);
            HookManager.AddHook(jetpackControlsHook, 0x15A38);
        }

        private static void ResetJetpackControls()
        {
            HookManager.RemoveHook(jetpackControlsHook);
        }

        public static void ApplyChaos()
        {
            if (chaosHook._freeAddress != 0)
            {
                return;
            }
            uint crashAddress = CrashObject.FindObjectAddress(0, 0);
            if (crashAddress == 0 || crashAddress == CrashObject.cacheOffset)
            {
                return;
            }
            //if (chaosOldGool.Count() == 0)
            //{
            //    uint goolAddress = CrashObject.GetGoolBytecodeAddressFromObject(crashAddress);
            //    for (uint i = 0; i < 5500 * 4; i += 4)
            //    {
            //        uint val = Memory.ReadUInt(goolAddress + i);
            //        if (val >> 20 == 0x38C)
            //        {
            //            chaosOldGool.Add(val);
            //            chaosOldGoolIndex.Add(i);
            //        }
            //    }
            //    //List<uint> chaosNewGool = [.. chaosOldGool];
            //    //Random.Shared.Shuffle(CollectionsMarshal.AsSpan(chaosNewGool));
            //    int j = 0;
            //    foreach (uint index in chaosOldGoolIndex)
            //    {
            //        Memory.Write(goolAddress + index, 0);
            //        j++;
            //    }
            //}
            //Log.Information($"Old gool: {chaosOldGool.Count()}");

            Memory.Write(Addresses.ScreenXDelta, 2);
            Memory.Write(Addresses.ScreenYDelta, 2);
            HookManager.AddHook(chaosHook, 0x15A10);
        }

        public static void ResetChaos()
        {
            Memory.Write(Addresses.ScreenX, 0);
            Memory.Write(Addresses.ScreenY, 0);
            HookManager.RemoveHook(chaosHook);
        }
    }
}
