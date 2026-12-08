namespace EcosDaAmazonia.Core;

/// <summary>
/// Central registry of globally prefixed identifiers to guarantee zero conflicts
/// with vanilla Stardew Valley, expansion mods (SVE, RSV, etc.), and decoration mods.
/// </summary>
public static class ModIds
{
    public const string Prefix = "Glenda.EcosDaAmazonia_";

    // Locations
    public const string LocVilaIgarape = Prefix + "VilaIgarape";
    public const string LocMiniMuseu = Prefix + "MiniMuseu";
    public const string LocFloresta = Prefix + "Floresta";
    public const string LocCasaIara = Prefix + "CasaIara";
    public const string LocCasaCaua = Prefix + "CasaCaua";
    public const string LocCasaTaina = Prefix + "CasaTaina";
    public const string LocCasaBenedito = Prefix + "CasaBenedito";
    public const string LocCasaJurema = Prefix + "CasaJurema";

    // NPCs
    public const string NpcIara = Prefix + "Iara";
    public const string NpcCaua = Prefix + "Caua";
    public const string NpcTaina = Prefix + "Taina";
    public const string NpcBenedito = Prefix + "Benedito";
    public const string NpcJurema = Prefix + "Jurema";

    // Monster drops (0..4)
    public const string ItemQuitinaEsmeralda = Prefix + "QuitinaEsmeralda";
    public const string ItemSedaDaFloresta = Prefix + "SedaDaFloresta";
    public const string ItemBrasaFatua = Prefix + "BrasaFatua";
    public const string ItemEscamaIridescente = Prefix + "EscamaIridescente";
    public const string ItemOrvalhoDourado = Prefix + "OrvalhoDourado";

    // Amazonian relics (5..7)
    public const string ItemVasoMarajoara = Prefix + "VasoMarajoara";
    public const string ItemMuiraquitaJade = Prefix + "MuiraquitaJade";
    public const string ItemMascaraTapajonica = Prefix + "MascaraTapajonica";

    // Fish (8..11)
    public const string ItemTambaqui = Prefix + "Tambaqui";
    public const string ItemTucunare = Prefix + "Tucunare";
    public const string ItemPirarucu = Prefix + "Pirarucu";
    public const string ItemPeixeBoiMistico = Prefix + "PeixeBoiMistico";

    // Fruits & crops (12..15)
    public const string ItemAcai = Prefix + "Acai";
    public const string ItemCupuacu = Prefix + "Cupuacu";
    public const string ItemGuaranaSilvestre = Prefix + "GuaranaSilvestre";
    public const string ItemMandioca = Prefix + "Mandioca";

    // Seeds (16..19)
    public const string ItemSementeAcai = Prefix + "SementeAcai";
    public const string ItemSementeCupuacu = Prefix + "SementeCupuacu";
    public const string ItemSementeGuarana = Prefix + "SementeGuarana";
    public const string ItemSementeMandioca = Prefix + "SementeMandioca";

    // Dishes (20..23)
    public const string ItemTigelaAcai = Prefix + "TigelaAcai";
    public const string ItemTacaca = Prefix + "Tacaca";
    public const string ItemSucoCupuacu = Prefix + "SucoCupuacu";
    public const string ItemPeixeTucupi = Prefix + "PeixeTucupi";

    // Special items (24..25)
    public const string ItemApitoBarqueiro = Prefix + "ApitoBarqueiro";
    public const string ItemGuaranaDourado = Prefix + "GuaranaDourado";

    // Shop, Mail & Flags
    public const string ShopTaina = Prefix + "ShopTaina";
    public const string MailBoasVindas = Prefix + "MailBoasVindas";
    public const string MailMuseuCompleto = Prefix + "MailMuseuCompleto";

    // ModData persistence keys
    public const string ModDataMuseumDonations = Prefix + "MuseumDonations";
    public const string ModDataAchievementUnlocked = Prefix + "AchievementGuaranaDourado";
    public const string ModDataGuaranaRewardClaimed = Prefix + "GuaranaRewardClaimed";
    public const string ModDataGuaranaConsumed = Prefix + "GuaranaDouradoConsumed";
    public const string ModDataMonsterId = Prefix + "MonsterId";
    public const string ModDataDropHandled = Prefix + "DropHandled";

    // Buff ID
    public const string BuffBencaoSamauma = Prefix + "BencaoSamauma";

    // Tile actions (custom)
    public const string ActionOpenMuseum = Prefix + "OpenMuseum";
    public const string ActionBoatReturn = Prefix + "BoatReturn";
    public const string ActionOpenShopTaina = Prefix + "OpenShopTaina";
    public const string ActionInspectGuaranaAltar = Prefix + "InspectGuaranaAltar";

    public static string QualifiedObject(string itemId) =>
        itemId.StartsWith("(O)", StringComparison.Ordinal) ? itemId : "(O)" + itemId;
}
