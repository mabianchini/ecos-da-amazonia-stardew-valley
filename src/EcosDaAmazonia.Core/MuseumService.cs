namespace EcosDaAmazonia.Core;

public sealed class MuseumState
{
    public HashSet<string> DonatedItemIds { get; } = new(StringComparer.Ordinal);
    public bool AchievementUnlocked { get; set; }
    public bool GuaranaRewardClaimed { get; set; }
    public bool GuaranaConsumed { get; set; }
}

public enum DonationOutcome
{
    InvalidItem,
    AlreadyDonated,
    Donated,
    DonatedAndCompleted
}

public sealed record DonationResult(
    DonationOutcome Outcome,
    int DonatedCount,
    int TotalRequired,
    bool UnlockedAchievementNow
);

/// <summary>
/// Pure, deterministic state machine for the Mini Museu Amazônico (Casa da Memória)
/// and the Guaraná Dourado achievement & reward flow.
/// </summary>
public sealed class MuseumService
{
    public MuseumState LoadFromModData(IDictionary<string, string> modData)
    {
        var state = new MuseumState();

        if (modData.TryGetValue(ModIds.ModDataMuseumDonations, out var raw) && !string.IsNullOrWhiteSpace(raw))
        {
            foreach (var token in raw.Split('|', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
            {
                var normalized = MuseumCatalog.NormalizeItemId(token);
                if (MuseumCatalog.IsAcceptable(normalized))
                    state.DonatedItemIds.Add(normalized);
            }
        }

        state.AchievementUnlocked = modData.TryGetValue(ModIds.ModDataAchievementUnlocked, out var ach) && ach == "true";
        state.GuaranaRewardClaimed = modData.TryGetValue(ModIds.ModDataGuaranaRewardClaimed, out var claimed) && claimed == "true";
        state.GuaranaConsumed = modData.TryGetValue(ModIds.ModDataGuaranaConsumed, out var consumed) && consumed == "true";

        // Self-heal consistency: if all items are donated, achievement must be unlocked.
        if (state.DonatedItemIds.Count >= MuseumCatalog.TotalRequiredItems)
            state.AchievementUnlocked = true;

        return state;
    }

    public void SaveToModData(MuseumState state, IDictionary<string, string> modData)
    {
        var ordered = state.DonatedItemIds.OrderBy(x => x, StringComparer.Ordinal);
        modData[ModIds.ModDataMuseumDonations] = string.Join("|", ordered);
        modData[ModIds.ModDataAchievementUnlocked] = state.AchievementUnlocked ? "true" : "false";
        modData[ModIds.ModDataGuaranaRewardClaimed] = state.GuaranaRewardClaimed ? "true" : "false";
        modData[ModIds.ModDataGuaranaConsumed] = state.GuaranaConsumed ? "true" : "false";
    }

    public bool CanDonate(MuseumState state, string? itemId)
    {
        if (string.IsNullOrWhiteSpace(itemId))
            return false;
        var normalized = MuseumCatalog.NormalizeItemId(itemId);
        return MuseumCatalog.IsAcceptable(normalized) && !state.DonatedItemIds.Contains(normalized);
    }

    public DonationResult TryDonate(MuseumState state, string? itemId)
    {
        if (string.IsNullOrWhiteSpace(itemId))
            return new DonationResult(DonationOutcome.InvalidItem, state.DonatedItemIds.Count, MuseumCatalog.TotalRequiredItems, false);

        var normalized = MuseumCatalog.NormalizeItemId(itemId);
        if (!MuseumCatalog.IsAcceptable(normalized))
            return new DonationResult(DonationOutcome.InvalidItem, state.DonatedItemIds.Count, MuseumCatalog.TotalRequiredItems, false);

        if (!state.DonatedItemIds.Add(normalized))
            return new DonationResult(DonationOutcome.AlreadyDonated, state.DonatedItemIds.Count, MuseumCatalog.TotalRequiredItems, false);

        bool completedNow = state.DonatedItemIds.Count >= MuseumCatalog.TotalRequiredItems && !state.AchievementUnlocked;
        if (completedNow)
        {
            state.AchievementUnlocked = true;
            return new DonationResult(DonationOutcome.DonatedAndCompleted, state.DonatedItemIds.Count, MuseumCatalog.TotalRequiredItems, true);
        }

        return new DonationResult(DonationOutcome.Donated, state.DonatedItemIds.Count, MuseumCatalog.TotalRequiredItems, false);
    }

    public bool TryMarkRewardClaimed(MuseumState state)
    {
        if (!state.AchievementUnlocked || state.GuaranaRewardClaimed)
            return false;

        state.GuaranaRewardClaimed = true;
        return true;
    }

    public bool TryMarkGuaranaConsumed(MuseumState state)
    {
        if (state.GuaranaConsumed)
            return false;

        state.GuaranaConsumed = true;
        return true;
    }
}
