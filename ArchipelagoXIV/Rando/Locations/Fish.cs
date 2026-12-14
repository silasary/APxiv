using FFXIVClientStructs.FFXIV.Client.Game.UI;
using System;
using System.Collections.Generic;
using System.Linq;

namespace ArchipelagoXIV.Rando.Locations
{
    internal class FishData
    {
        //public string Name;
        public int Id;
        public int Level;
        public Dictionary<string, List<string>> BaitsToZone;
        public Region[] Regions;
        public string[] Intuition;
    }

    internal class Fish : Location
    {
        public Fish(ApState apState, long id, string name) : base(apState, id, name)
        {
            Data = APData.FishData[name];
            region = Data?.Regions?.FirstOrDefault();
        }

        public FishData Data { get; }


        public override bool IsAccessible()
        {
            if (Completed)
                return false;
            if (stale)
            {
                stale = false;

                var allMissingLocations = apState?.session?.Locations?.AllMissingLocations;
                if (allMissingLocations == null)
                    return Accessible = false;
                if (!allMissingLocations.Contains(ApId))
                    return Accessible = false;
                if (!Logic.Level(Data.Level, "FSH")(apState, false))
                    return Accessible = false;
                var region = Data.Regions.FirstOrDefault(r => RegionContainer.CanReach(apState, r) && Data.BaitsToZone[r.Name].Any(b => apState.Items.Contains(b)));
                if (region == null)
                    return Accessible = false;
                else
                    this.region = region;
                if (!Data.Intuition.All(b => apState.Items.Contains(b)))
                    return Accessible = false;
                return Accessible = true;
            }
            return Accessible;
        }

        internal unsafe bool OutOfLogic()
        {
            var currentBait = PlayerState.Instance()->FishingBait;
            var currentBaitName = ArchipelagoXIV.Data.Items[currentBait].Name.ExtractText();
            if (!apState.Items.Contains(currentBaitName))
            {
                DalamudApi.ShowError($"{currentBaitName} has not been found in the Multiworld.");
                return false;
            }
            if (!Logic.Level(Data.Level, "FSH")(apState, false))
            {
                DalamudApi.ShowError($"Current level is not in logic. Requires FSH level {Data.Level}");
                return false;
            }
            return true;

        }

        public override string ExtraText
        {
            get
            {
                if (region == null)
                    return string.Empty;

                var baitText = Data.BaitsToZone[region.Name].FirstOrDefault(b => apState.Items.Contains(b));
                return $"{baitText} in {region.Name}";
            }
        }
    }
}
