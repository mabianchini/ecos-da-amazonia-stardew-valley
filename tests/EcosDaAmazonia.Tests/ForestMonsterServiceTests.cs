using EcosDaAmazonia.Core;
using Xunit;

namespace EcosDaAmazonia.Tests;

public sealed class ForestMonsterServiceTests
{
    private readonly ForestLootService lootService = new();

    [Fact]
    public void Catalog_Contains5DistinctAmazonianMonstersWithValidDrops()
    {
        Assert.Equal(5, ForestMonsterCatalog.Monsters.Count);
        Assert.Equal(5, ForestMonsterCatalog.Monsters.Select(m => m.Id).Distinct(StringComparer.Ordinal).Count());
        Assert.All(ForestMonsterCatalog.Monsters, m =>
        {
            Assert.StartsWith(ModIds.Prefix, m.Id);
            Assert.True(MuseumCatalog.IsAcceptable(m.PrimaryDropItemId));
            Assert.True(MuseumCatalog.IsAcceptable(m.BonusRelicItemId));
            Assert.True(m.MaxHealth > 0);
            Assert.True(m.DamageToFarmer > 0);
        });
    }

    [Fact]
    public void BuildDailySpawnRoster_GuaranteesAll5SpeciesWhenCountAtLeast5()
    {
        int seq = 0;
        var roster = this.lootService.BuildDailySpawnRoster(10, max => seq++ % max);

        Assert.Equal(10, roster.Count);
        var distinctIds = roster.Select(m => m.Id).ToHashSet(StringComparer.Ordinal);
        Assert.Equal(5, distinctIds.Count);
    }

    [Fact]
    public void RollDrops_AwardsPrimaryAndBonusRelicOnLowRoll()
    {
        var monster = ForestMonsterCatalog.Monsters[0];
        var drops = this.lootService.RollDrops(monster, () => 0.01, dailyLuck: 0.05);

        Assert.Contains(monster.PrimaryDropItemId, drops);
        Assert.Contains(monster.BonusRelicItemId, drops);
    }

    [Fact]
    public void RollDrops_DropsNothingWhenRollExceedsThresholds()
    {
        var monster = ForestMonsterCatalog.Monsters[0];
        var drops = this.lootService.RollDrops(monster, () => 0.999, dailyLuck: 0.0);

        Assert.Empty(drops);
    }
}
