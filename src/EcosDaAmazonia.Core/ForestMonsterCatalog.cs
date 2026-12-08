namespace EcosDaAmazonia.Core;

public enum MonsterArchetype
{
    Beetle,
    Spider,
    FireSpirit,
    ShadowFish,
    DartFrog
}

public sealed record ForestMonsterDefinition(
    string Id,
    string DisplayNameKey,
    MonsterArchetype Archetype,
    int MaxHealth,
    int DamageToFarmer,
    int Speed,
    int ExperienceGained,
    string PrimaryDropItemId,
    double PrimaryDropChance,
    string BonusRelicItemId,
    double BonusRelicChance,
    string SpriteAssetPath,
    int TintR,
    int TintG,
    int TintB
);

public static class ForestMonsterCatalog
{
    public const string BesouroHercules = ModIds.Prefix + "BesouroHercules";
    public const string AranhaNevoa = ModIds.Prefix + "AranhaNevoa";
    public const string EspiritoBoitata = ModIds.Prefix + "EspiritoBoitata";
    public const string PiranhaIgapo = ModIds.Prefix + "PiranhaIgapo";
    public const string SapoFlecha = ModIds.Prefix + "SapoFlecha";

    public static readonly IReadOnlyList<ForestMonsterDefinition> Monsters = new[]
    {
        new ForestMonsterDefinition(
            Id: BesouroHercules,
            DisplayNameKey: "monster.besouro.name",
            Archetype: MonsterArchetype.Beetle,
            MaxHealth: 95,
            DamageToFarmer: 10,
            Speed: 2,
            ExperienceGained: 14,
            PrimaryDropItemId: ModIds.ItemQuitinaEsmeralda,
            PrimaryDropChance: 0.85,
            BonusRelicItemId: ModIds.ItemVasoMarajoara,
            BonusRelicChance: 0.14,
            SpriteAssetPath: "Mods/Glenda.EcosDaAmazonia/Monsters/BesouroHercules",
            TintR: 90, TintG: 215, TintB: 135
        ),
        new ForestMonsterDefinition(
            Id: AranhaNevoa,
            DisplayNameKey: "monster.aranha.name",
            Archetype: MonsterArchetype.Spider,
            MaxHealth: 110,
            DamageToFarmer: 12,
            Speed: 3,
            ExperienceGained: 16,
            PrimaryDropItemId: ModIds.ItemSedaDaFloresta,
            PrimaryDropChance: 0.85,
            BonusRelicItemId: ModIds.ItemMascaraTapajonica,
            BonusRelicChance: 0.14,
            SpriteAssetPath: "Mods/Glenda.EcosDaAmazonia/Monsters/AranhaNevoa",
            TintR: 160, TintG: 210, TintB: 230
        ),
        new ForestMonsterDefinition(
            Id: EspiritoBoitata,
            DisplayNameKey: "monster.boitata.name",
            Archetype: MonsterArchetype.FireSpirit,
            MaxHealth: 140,
            DamageToFarmer: 16,
            Speed: 3,
            ExperienceGained: 22,
            PrimaryDropItemId: ModIds.ItemBrasaFatua,
            PrimaryDropChance: 0.90,
            BonusRelicItemId: ModIds.ItemMuiraquitaJade,
            BonusRelicChance: 0.16,
            SpriteAssetPath: "Mods/Glenda.EcosDaAmazonia/Monsters/EspiritoBoitata",
            TintR: 255, TintG: 145, TintB: 60
        ),
        new ForestMonsterDefinition(
            Id: PiranhaIgapo,
            DisplayNameKey: "monster.piranha.name",
            Archetype: MonsterArchetype.ShadowFish,
            MaxHealth: 120,
            DamageToFarmer: 14,
            Speed: 3,
            ExperienceGained: 18,
            PrimaryDropItemId: ModIds.ItemEscamaIridescente,
            PrimaryDropChance: 0.85,
            BonusRelicItemId: ModIds.ItemVasoMarajoara,
            BonusRelicChance: 0.14,
            SpriteAssetPath: "Mods/Glenda.EcosDaAmazonia/Monsters/PiranhaIgapo",
            TintR: 110, TintG: 175, TintB: 255
        ),
        new ForestMonsterDefinition(
            Id: SapoFlecha,
            DisplayNameKey: "monster.sapo.name",
            Archetype: MonsterArchetype.DartFrog,
            MaxHealth: 130,
            DamageToFarmer: 15,
            Speed: 4,
            ExperienceGained: 20,
            PrimaryDropItemId: ModIds.ItemOrvalhoDourado,
            PrimaryDropChance: 0.90,
            BonusRelicItemId: ModIds.ItemMuiraquitaJade,
            BonusRelicChance: 0.16,
            SpriteAssetPath: "Mods/Glenda.EcosDaAmazonia/Monsters/SapoFlecha",
            TintR: 245, TintG: 215, TintB: 75
        ),
    };

    private static readonly Dictionary<string, ForestMonsterDefinition> ById =
        Monsters.ToDictionary(m => m.Id, StringComparer.Ordinal);

    public static ForestMonsterDefinition? Find(string? monsterId) =>
        !string.IsNullOrWhiteSpace(monsterId) && ById.TryGetValue(monsterId, out var def) ? def : null;
}

public sealed class ForestLootService
{
    /// <summary>
    /// Resolves item drops when an Amazonian forest monster is defeated.
    /// Accepts a deterministic random source [0, 1) for unit testing.
    /// </summary>
    public IReadOnlyList<string> RollDrops(ForestMonsterDefinition monster, Func<double> nextDouble, double dailyLuck = 0.0)
    {
        var drops = new List<string>();
        double luckBonus = Math.Clamp(dailyLuck * 0.5, -0.05, 0.10);

        if (nextDouble() <= Math.Clamp(monster.PrimaryDropChance + luckBonus, 0.1, 1.0))
            drops.Add(monster.PrimaryDropItemId);

        if (nextDouble() <= Math.Clamp(monster.BonusRelicChance + luckBonus, 0.02, 0.50))
            drops.Add(monster.BonusRelicItemId);

        return drops;
    }

    /// <summary>
    /// Selects a balanced daily spawn roster for Floresta da Samaúma, ensuring at least one
    /// of each of the 5 monster species when count >= 5 so players can always farm all drops.
    /// </summary>
    public IReadOnlyList<ForestMonsterDefinition> BuildDailySpawnRoster(int desiredCount, Func<int, int> nextInt)
    {
        if (desiredCount <= 0)
            return Array.Empty<ForestMonsterDefinition>();

        var result = new List<ForestMonsterDefinition>(desiredCount);
        var catalog = ForestMonsterCatalog.Monsters;

        int guaranteed = Math.Min(desiredCount, catalog.Count);
        for (int i = 0; i < guaranteed; i++)
            result.Add(catalog[i]);

        for (int i = guaranteed; i < desiredCount; i++)
            result.Add(catalog[Math.Abs(nextInt(catalog.Count)) % catalog.Count]);

        return result;
    }
}
