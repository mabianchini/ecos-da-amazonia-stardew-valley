using EcosDaAmazonia.Core;
using Xunit;

namespace EcosDaAmazonia.Tests;

public sealed class MuseumServiceTests
{
    private readonly MuseumService service = new();

    [Fact]
    public void Catalog_HasExactly12UniquePrefixedItems()
    {
        Assert.Equal(12, MuseumCatalog.TotalRequiredItems);
        Assert.Equal(12, MuseumCatalog.Items.Count);
        Assert.Equal(12, MuseumCatalog.Items.Select(i => i.ItemId).Distinct(StringComparer.Ordinal).Count());
        Assert.All(MuseumCatalog.Items, item => Assert.StartsWith(ModIds.Prefix, item.ItemId));
    }

    [Fact]
    public void TryDonate_RejectsNonCollectionItems()
    {
        var state = new MuseumState();
        var result = this.service.TryDonate(state, "(O)74"); // Prismatic Shard is not in Amazonian museum
        Assert.Equal(DonationOutcome.InvalidItem, result.Outcome);
        Assert.Equal(0, result.DonatedCount);
        Assert.False(result.UnlockedAchievementNow);
    }

    [Fact]
    public void TryDonate_PreventsDuplicateDonations()
    {
        var state = new MuseumState();
        var first = this.service.TryDonate(state, ModIds.ItemQuitinaEsmeralda);
        var second = this.service.TryDonate(state, ModIds.QualifiedObject(ModIds.ItemQuitinaEsmeralda));

        Assert.Equal(DonationOutcome.Donated, first.Outcome);
        Assert.Equal(1, first.DonatedCount);
        Assert.Equal(DonationOutcome.AlreadyDonated, second.Outcome);
        Assert.Equal(1, second.DonatedCount);
    }

    [Fact]
    public void TryDonate_CompletingAll12ItemsUnlocksGuaranaDouradoAchievementOnce()
    {
        var state = new MuseumState();

        for (int i = 0; i < MuseumCatalog.Items.Count - 1; i++)
        {
            var r = this.service.TryDonate(state, MuseumCatalog.Items[i].ItemId);
            Assert.Equal(DonationOutcome.Donated, r.Outcome);
            Assert.False(r.UnlockedAchievementNow);
            Assert.False(state.AchievementUnlocked);
        }

        var final = this.service.TryDonate(state, MuseumCatalog.Items[^1].ItemId);
        Assert.Equal(DonationOutcome.DonatedAndCompleted, final.Outcome);
        Assert.Equal(12, final.DonatedCount);
        Assert.True(final.UnlockedAchievementNow);
        Assert.True(state.AchievementUnlocked);

        // Reward can be claimed once
        Assert.True(this.service.TryMarkRewardClaimed(state));
        Assert.False(this.service.TryMarkRewardClaimed(state));

        // Guaraná Dourado permanent bonus can be consumed once
        Assert.True(this.service.TryMarkGuaranaConsumed(state));
        Assert.False(this.service.TryMarkGuaranaConsumed(state));
    }

    [Fact]
    public void SaveAndLoadModData_PreservesFullProgressAndAchievement()
    {
        var original = new MuseumState();
        foreach (var item in MuseumCatalog.Items)
            this.service.TryDonate(original, item.ItemId);
        this.service.TryMarkRewardClaimed(original);
        this.service.TryMarkGuaranaConsumed(original);

        var modData = new Dictionary<string, string>();
        this.service.SaveToModData(original, modData);

        var loaded = this.service.LoadFromModData(modData);
        Assert.Equal(12, loaded.DonatedItemIds.Count);
        Assert.True(loaded.AchievementUnlocked);
        Assert.True(loaded.GuaranaRewardClaimed);
        Assert.True(loaded.GuaranaConsumed);
    }
}
