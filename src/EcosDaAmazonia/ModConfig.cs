using StardewModdingAPI;
using StardewModdingAPI.Utilities;

namespace EcosDaAmazonia;

public sealed class ModConfig
{
    public KeybindList TravelHotkey { get; set; } = new(SButton.F7);
    public int DailyForestMonsterCount { get; set; } = 10;
    public bool AutoDeliverWelcomeMail { get; set; } = true;
    public bool ShowMuseumPedestalVisuals { get; set; } = true;
}
