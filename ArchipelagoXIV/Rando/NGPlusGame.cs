using Archipelago.MultiClient.Net.Enums;
using Archipelago.MultiClient.Net.Models;
using Archipelago.MultiClient.Net.Packets;
using System;
using System.Collections.Generic;
using System.Linq;

namespace ArchipelagoXIV.Rando
{
    internal class NGPlusGame : BaseGame
    {
        public NGPlusGame(ApState apState, bool IsManual) : base(apState)
        {
            this.GoalCount = 50;
            isManual = IsManual;
        }

        private readonly string[] Jobs = [.. Data.ClassJobs.Where(j => j.ClassJobCategory.Value.RowId == 30 || j.ClassJobCategory.Value.RowId == 31).Select(j => j.Abbreviation.ExtractText())];
        private readonly bool isManual;
        private long GoalCount;
        private long McGuffinCount;
        private long BossKeyPiecesNeeded;
        private long BossKeyCollected = 0;
        private string BossKeyItemName = "";


        public override string Name => isManual ? "Manual_FFXIV_Silasary" : "Final Fantasy XIV";
        public long ExtraDungeonChecks { get; private set; } = 0;

        public override int MaxLevel() => Jobs.Max(MaxLevel);

        public override int MaxLevel(string job) => apState.Items.Count(i => i == $"5 {job} Levels") * 5;

        internal override void ProcessItem(ItemInfo item, string itemName)
        {
            base.ProcessItem(item, itemName);
            if (itemName.EndsWith("Levels"))
            {
                var words = itemName.Split(' ');
                var job = Data.ClassJobs.First(j => j.Abbreviation == words[1]);
                Levels[job] = MaxLevel(job);
                if (item.Flags.HasFlag(ItemFlags.Advancement) && !this.ProgJobs.Contains(job))
                {
                    this.ProgJobs.Add(job);
                }
            }

            if (GoalType == VictoryType.McGuffin && (McGuffinCount = apState.Items.Count(i => i == "Memory of a Distant World")) >= GoalCount)
            {
                apState.CompleteGame();
            }
            if (BossKeyPiecesNeeded > 0 && itemName == BossKeyItemName)
            {
                BossKeyCollected = apState.Items.Count(i => i == BossKeyItemName);
                if (BossKeyCollected >= BossKeyPiecesNeeded)
                    DalamudApi.ShowToast($"You may now challenge {GoalDutyName}");
            }
        }

        internal void OnGoalDutyCompleted()
        {
            if (BossKeyCollected >= BossKeyPiecesNeeded)
                apState.CompleteGame();
            else
                DalamudApi.Echo($"You do not have enough {BossKeyItemName}s to goal.");
        }

        internal override void HandleSlotData(Dictionary<string, object> slotData)
        {
            base.HandleSlotData(slotData);

            // Prior to version 0.30.0, "Defeat Shinryu" was goal 1, and the ARR/HW bosses were after it.
            if (WorldVersion < new Version(0, 30, 0))
            {
                if (Goal == 1)
                    Goal = (int)VictoryType.DefeatShinryu;
                else if (Goal == 2)
                    Goal = (int)VictoryType.DefeatUltimaWeapon;
                else if (Goal == 3)
                    Goal = (int)VictoryType.DefeatThordan;
                else if (Goal == 4)
                    Goal = (int)VictoryType.DefeatNidhogg;
            }

            this.GoalCount = (long)slotData["mcguffins_needed"];

            if (SlotData.TryGetValue("extra_dungeon_checks", out var extra_dungeon_checks))
                this.ExtraDungeonChecks = (long)extra_dungeon_checks;
            if (SlotData.TryGetValue("boss_key_pieces", out var boss_key_pieces))
                this.BossKeyPiecesNeeded = (long)boss_key_pieces;
            if (SlotData.TryGetValue("boss_key_item", out var boss_key_item))
                this.BossKeyItemName = boss_key_item as string ?? "";

            if (GoalType == VictoryType.McGuffin)
                DalamudApi.PluginLog.Information($"Goal is {GoalCount} Memories.");
            else
                DalamudApi.PluginLog.Information($"Goal is {GoalDutyName}.");
        }

        internal override string GoalString()
        {
            if (Goal == 0)
                return $"{McGuffinCount}/{GoalCount} Memories of a Distant World recovered";

            var baseString = base.GoalString();

            if (BossKeyPiecesNeeded > 0 && !string.IsNullOrEmpty(BossKeyItemName))
            {
                var collected = BossKeyCollected;

                if (BossKeyPiecesNeeded == 1)
                    return $"{baseString} [Key: {(collected >= 1 ? "obtained" : "missing")}]";

                return $"{baseString} [{collected}/{BossKeyPiecesNeeded} key pieces]";
            }

            return baseString;
        }

        internal string GoalDutyName => GoalType switch
        {
            VictoryType.DefeatUltimaWeapon => "The Porta Decumana",
            VictoryType.DefeatThordan => "The Singularity Reactor",
            VictoryType.DefeatNidhogg => "The Final Steps of Faith",
            VictoryType.DefeatShinryu => "The Royal Menagerie",
            VictoryType.DefeatTsukuyomi => "Castrum Fluminis",
            VictoryType.DefeatHades => "The Dying Gasp",
            VictoryType.DefeatWarriorOfLight => "The Seat of Sacrifice",
            VictoryType.DefeatEndsinger => "The Final Day",
            VictoryType.DefeatZeromus => "The Abyssal Fracture",
            VictoryType.DefeatSphene => "The Interphos",
            VictoryType.DefeatNecron => "The Ageless Necropolis",
            VictoryType.DefeatTwintania => "The Binding Coil of Bahamut - Turn 5",
            VictoryType.DefeatNael => "The Second Coil of Bahamut - Turn 4",
            VictoryType.DefeatBahamutPrime => "The Final Coil of Bahamut - Turn 4",
            VictoryType.DefeatManipulator => "Alexander - The Burden of the Father",
            VictoryType.DefeatBruteJustice => "Alexander - The Burden of the Son",
            VictoryType.DefeatAlexanderPrime => "Alexander - The Soul of the Creator",
            VictoryType.DefeatExdeath => "Deltascape V4.0",
            VictoryType.DefeatKefka => "Sigmascape V4.0",
            VictoryType.DefeatOmegaMF => "Alphascape V4.0",
            VictoryType.DefeatTitanEden => "Eden's Gate: Sepulture",
            VictoryType.DefeatShivaEden => "Eden's Verse: Refulgence",
            VictoryType.DefeatEdensPromise => "Eden's Promise: Eternity",
            VictoryType.DefeatHesperos => "Asphodelos: The Fourth Circle",
            VictoryType.DefeatHephaistos => "Abyssos: The Eighth Circle",
            VictoryType.DefeatAthena => "Anabaseios: The Twelfth Circle",
            VictoryType.DefeatWickedThunder => "AAC Light-heavyweight M4",
            VictoryType.DefeatHowlingBlade => "AAC Cruiserweight M4",
            VictoryType.DefeatLindwurm => "AAC Heavyweight M4",
            VictoryType.DefeatBockman => "Under the Armor",
            VictoryType.DefeatToxicTamlyn => "More than a Feeler",
            _ => "",
        };

        internal override VictoryType GoalType => Goal switch
        {
            0 => VictoryType.McGuffin,
            1 => VictoryType.DefeatUltimaWeapon,
            2 => VictoryType.DefeatThordan,
            3 => VictoryType.DefeatNidhogg,
            4 => VictoryType.DefeatShinryu,
            5 => VictoryType.DefeatTsukuyomi,
            6 => VictoryType.DefeatHades,
            7 => VictoryType.DefeatWarriorOfLight,
            8 => VictoryType.DefeatEndsinger,
            9 => VictoryType.DefeatZeromus,
            10 => VictoryType.DefeatSphene,
            11 => VictoryType.DefeatNecron,
            12 => VictoryType.DefeatTwintania,
            13 => VictoryType.DefeatNael,
            14 => VictoryType.DefeatBahamutPrime,
            15 => VictoryType.DefeatManipulator,
            16 => VictoryType.DefeatBruteJustice,
            17 => VictoryType.DefeatAlexanderPrime,
            18 => VictoryType.DefeatExdeath,
            19 => VictoryType.DefeatKefka,
            20 => VictoryType.DefeatOmegaMF,
            21 => VictoryType.DefeatTitanEden,
            22 => VictoryType.DefeatShivaEden,
            23 => VictoryType.DefeatEdensPromise,
            24 => VictoryType.DefeatHesperos,
            25 => VictoryType.DefeatHephaistos,
            26 => VictoryType.DefeatAthena,
            27 => VictoryType.DefeatWickedThunder,
            28 => VictoryType.DefeatHowlingBlade,
            29 => VictoryType.DefeatLindwurm,
            30 => VictoryType.DefeatBockman,
            31 => VictoryType.DefeatToxicTamlyn,
            _ => VictoryType.Unknown,
        };

        public override bool HasMapItems => true;

        internal override void Ready()
        {
            McGuffinCount = apState.Items.Count(i => i == "Memory of a Distant World");
            BossKeyCollected = (long)apState.Items.Count(i => i == BossKeyItemName);
        }
    }
}
