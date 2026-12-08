namespace EcosDaAmazonia.Core;

public enum MuseumCategory
{
    MonsterDrop,
    Relic,
    Fish,
    Flora
}

public sealed record MuseumItemDefinition(
    string ItemId,
    string DisplayNameKey,
    string LoreKey,
    MuseumCategory Category,
    int PedestalIndex,
    int PedestalTileX,
    int PedestalTileY
);

/// <summary>
/// Defines the 12-item collection of the Casa da Memória (Mini Museu Amazônico)
/// and its final reward: the Guaraná Dourado achievement & permanent vigor bonus.
/// </summary>
public static class MuseumCatalog
{
    public const int TotalRequiredItems = 12;
    public const int GuaranaMaxStaminaBonus = 34;

    public static readonly IReadOnlyList<MuseumItemDefinition> Items = new[]
    {
        // Top row of pedestals (y = 5): 5 monster drops + 1 relic
        new MuseumItemDefinition(ModIds.ItemQuitinaEsmeralda, "item.quitina.name", "museum.lore.quitina", MuseumCategory.MonsterDrop, 0, 3, 5),
        new MuseumItemDefinition(ModIds.ItemSedaDaFloresta, "item.seda.name", "museum.lore.seda", MuseumCategory.MonsterDrop, 1, 5, 5),
        new MuseumItemDefinition(ModIds.ItemBrasaFatua, "item.brasa.name", "museum.lore.brasa", MuseumCategory.MonsterDrop, 2, 7, 5),
        new MuseumItemDefinition(ModIds.ItemEscamaIridescente, "item.escama.name", "museum.lore.escama", MuseumCategory.MonsterDrop, 3, 11, 5),
        new MuseumItemDefinition(ModIds.ItemOrvalhoDourado, "item.orvalho.name", "museum.lore.orvalho", MuseumCategory.MonsterDrop, 4, 13, 5),
        new MuseumItemDefinition(ModIds.ItemVasoMarajoara, "item.vaso.name", "museum.lore.vaso", MuseumCategory.Relic, 5, 15, 5),

        // Bottom row of pedestals (y = 8): 2 relics + 2 rare fish + 2 Amazonian fruits
        new MuseumItemDefinition(ModIds.ItemMuiraquitaJade, "item.muiraquita.name", "museum.lore.muiraquita", MuseumCategory.Relic, 6, 3, 8),
        new MuseumItemDefinition(ModIds.ItemMascaraTapajonica, "item.mascara.name", "museum.lore.mascara", MuseumCategory.Relic, 7, 5, 8),
        new MuseumItemDefinition(ModIds.ItemPirarucu, "item.pirarucu.name", "museum.lore.pirarucu", MuseumCategory.Fish, 8, 7, 8),
        new MuseumItemDefinition(ModIds.ItemPeixeBoiMistico, "item.peixeboi.name", "museum.lore.peixeboi", MuseumCategory.Fish, 9, 11, 8),
        new MuseumItemDefinition(ModIds.ItemAcai, "item.acai.name", "museum.lore.acai", MuseumCategory.Flora, 10, 13, 8),
        new MuseumItemDefinition(ModIds.ItemCupuacu, "item.cupuacu.name", "museum.lore.cupuacu", MuseumCategory.Flora, 11, 15, 8),
    };

    private static readonly Dictionary<string, MuseumItemDefinition> ById =
        Items.ToDictionary(i => i.ItemId, StringComparer.Ordinal);

    public static bool IsAcceptable(string? itemId) =>
        !string.IsNullOrWhiteSpace(itemId) && ById.ContainsKey(NormalizeItemId(itemId));

    public static MuseumItemDefinition? Find(string? itemId)
    {
        if (string.IsNullOrWhiteSpace(itemId))
            return null;
        return ById.TryGetValue(NormalizeItemId(itemId), out var def) ? def : null;
    }

    public static string NormalizeItemId(string itemId) =>
        itemId.StartsWith("(O)", StringComparison.Ordinal) ? itemId[3..] : itemId;
}
