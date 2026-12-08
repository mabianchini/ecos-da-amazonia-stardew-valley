using EcosDaAmazonia.Core;
using Microsoft.Xna.Framework;
using StardewModdingAPI;
using StardewValley;
using StardewValley.Monsters;

namespace EcosDaAmazonia.Services;

/// <summary>
/// Manages daily spawning and guaranteed Amazonian item drops for the 5 custom monsters
/// inside Floresta da Samaúma without depending on or conflicting with Farm Type Manager.
/// </summary>
public sealed class ForestMonsterSpawner
{
    private readonly IModHelper helper;
    private readonly IMonitor monitor;
    private readonly Func<ModConfig> getConfig;
    private readonly ForestLootService lootService = new();

    // Curated walkable clearing anchors inside FlorestaDaSamauma.tmx (far from water & south warp)
    private static readonly Point[] SpawnAnchors =
    {
        new(8, 24), new(12, 26), new(14, 22), new(7, 20),
        new(8, 12), new(12, 9), new(16, 12), new(10, 7),
        new(20, 10), new(23, 12), new(21, 7), new(24, 9),
        new(38, 11), new(39, 16), new(38, 22), new(37, 25),
        new(18, 22), new(15, 27), new(23, 25), new(11, 15)
    };

    public ForestMonsterSpawner(IModHelper helper, IMonitor monitor, Func<ModConfig> getConfig)
    {
        this.helper = helper;
        this.monitor = monitor;
        this.getConfig = getConfig;
    }

    public int RespawnDailyMonsters()
    {
        if (!Context.IsMainPlayer)
            return 0;

        GameLocation? forest = Game1.getLocationFromName(ModIds.LocFloresta);
        if (forest is null)
            return 0;

        // Clear previous day's Amazonian monsters cleanly
        for (int i = forest.characters.Count - 1; i >= 0; i--)
        {
            if (forest.characters[i] is Monster m && m.modData.ContainsKey(ModIds.ModDataMonsterId))
                forest.characters.RemoveAt(i);
        }

        int desiredCount = Math.Clamp(this.getConfig().DailyForestMonsterCount, 5, 20);
        IReadOnlyList<ForestMonsterDefinition> roster =
            this.lootService.BuildDailySpawnRoster(desiredCount, max => Game1.random.Next(max));

        var usedTiles = new HashSet<Point>();
        int spawned = 0;

        for (int i = 0; i < roster.Count; i++)
        {
            ForestMonsterDefinition def = roster[i];
            Point tile = this.PickSafeSpawnTile(forest, usedTiles, i);
            usedTiles.Add(tile);

            Monster monster = this.CreateMonsterInstance(def, tile);
            forest.characters.Add(monster);
            spawned++;
        }

        this.monitor.Log($"[Ecos da Amazônia] {spawned} monstros amazônicos gerados na Floresta da Samaúma.", LogLevel.Trace);
        return spawned;
    }

    public void CheckDefeatedMonstersInForest()
    {
        if (!Context.IsWorldReady || !Context.IsMainPlayer)
            return;

        GameLocation? forest = Game1.getLocationFromName(ModIds.LocFloresta);
        if (forest is null)
            return;

        foreach (NPC npc in forest.characters)
        {
            if (npc is Monster m && m.Health <= 0)
                this.TryDropLootForMonster(forest, m);
        }
    }

    public void HandleRemovedNpcs(GameLocation location, IEnumerable<NPC> removed)
    {
        if (!Context.IsMainPlayer || location.Name != ModIds.LocFloresta)
            return;

        foreach (NPC npc in removed)
        {
            if (npc is Monster m && m.Health <= 0)
                this.TryDropLootForMonster(location, m);
        }
    }

    private void TryDropLootForMonster(GameLocation forest, Monster monster)
    {
        if (!monster.modData.TryGetValue(ModIds.ModDataMonsterId, out string? monsterId))
            return;

        if (monster.modData.TryGetValue(ModIds.ModDataDropHandled, out string? handled) && handled == "true")
            return;

        monster.modData[ModIds.ModDataDropHandled] = "true";

        ForestMonsterDefinition? def = ForestMonsterCatalog.Find(monsterId);
        if (def is null)
            return;

        IReadOnlyList<string> drops = this.lootService.RollDrops(
            def,
            () => Game1.random.NextDouble(),
            Game1.player.DailyLuck
        );

        Vector2 origin = monster.Position;
        foreach (string itemId in drops)
        {
            Item item = ItemRegistry.Create(ModIds.QualifiedObject(itemId), 1);
            Game1.createItemDebris(item, origin, Game1.random.Next(4), forest);
        }
    }

    private Monster CreateMonsterInstance(ForestMonsterDefinition def, Point tile)
    {
        Vector2 pixelPos = new(tile.X * Game1.tileSize, tile.Y * Game1.tileSize);
        var tint = new Color(def.TintR, def.TintG, def.TintB);

        Monster monster = def.Archetype switch
        {
            MonsterArchetype.Beetle => new GreenSlime(pixelPos, tint),
            MonsterArchetype.Spider => new DustSpirit(pixelPos),
            MonsterArchetype.FireSpirit => new Bat(pixelPos),
            MonsterArchetype.ShadowFish => new Bat(pixelPos),
            MonsterArchetype.DartFrog => new GreenSlime(pixelPos, tint),
            _ => new GreenSlime(pixelPos, tint)
        };

        string localizedName = this.helper.Translation.Get(def.DisplayNameKey);
        monster.Name = def.Id;
        monster.displayName = localizedName;
        monster.MaxHealth = def.MaxHealth;
        monster.Health = def.MaxHealth;
        monster.DamageToFarmer = def.DamageToFarmer;
        monster.Speed = def.Speed;
        monster.ExperienceGained = def.ExperienceGained;
        monster.objectsToDrop.Clear();
        monster.modData[ModIds.ModDataMonsterId] = def.Id;
        monster.modData[ModIds.ModDataDropHandled] = "false";

        try
        {
            monster.Sprite = new AnimatedSprite(def.SpriteAssetPath, 0, 16, 24);
        }
        catch (Exception ex)
        {
            this.monitor.Log($"Sprite fallback para monstro {def.Id}: {ex.Message}", LogLevel.Trace);
        }

        return monster;
    }

    private Point PickSafeSpawnTile(GameLocation forest, HashSet<Point> used, int seedIndex)
    {
        for (int offset = 0; offset < SpawnAnchors.Length; offset++)
        {
            Point candidate = SpawnAnchors[(seedIndex + offset) % SpawnAnchors.Length];
            if (used.Contains(candidate))
                continue;

            if (!forest.isWaterTile(candidate.X, candidate.Y) && forest.isTilePassable(new Vector2(candidate.X, candidate.Y)))
                return candidate;
        }

        return new Point(12, 22);
    }
}
