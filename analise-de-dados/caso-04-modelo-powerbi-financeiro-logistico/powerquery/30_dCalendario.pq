// Calendário com anos completos, do primeiro ao último ano que aparece nos dados.
// As colunas de período (AnoDaAnalise, AteMesBase, MesBase, Situacao) seguem a Config.
let
    Ano = dConfig{0}[Ano],
    DataBase = dConfig{0}[DataBase],
    FimMesBase = Date.EndOfMonth(DataBase),
    Datas = List.RemoveNulls(
        {#date(Ano, 1, 1), #date(Ano, 12, 31), DataBase}
        & {List.Min(fLancamentos[DataCompetencia]), List.Max(fLancamentos[DataCompetencia])}
        & {List.Min(fLancamentos[DataCaixa]), List.Max(fLancamentos[DataCaixa])}
        & {List.Min(fOperacao[Mes]), List.Max(fOperacao[Mes])}
        & {List.Min(fManutencao[Data]), List.Max(fManutencao[Data])}
    ),
    Inicio = #date(Date.Year(List.Min(Datas)), 1, 1),
    Fim = #date(Date.Year(List.Max(Datas)), 12, 31),
    Lista = List.Dates(Inicio, Duration.Days(Fim - Inicio) + 1, #duration(1, 0, 0, 0)),
    Tabela = Table.FromList(Lista, Splitter.SplitByNothing(), type table [Data = date]),
    NomesMes = {"jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"},
    ColAno = Table.AddColumn(Tabela, "Ano", each Date.Year([Data]), Int64.Type),
    ColMesNum = Table.AddColumn(ColAno, "MesNum", each Date.Month([Data]), Int64.Type),
    ColMesInicio = Table.AddColumn(ColMesNum, "MesInicio", each Date.StartOfMonth([Data]), type date),
    ColNomeMes = Table.AddColumn(ColMesInicio, "NomeMes", each NomesMes{[MesNum] - 1}, type text),
    ColMes = Table.AddColumn(ColNomeMes, "Mes", each [NomeMes] & "/" & Text.End(Text.From([Ano]), 2), type text),
    ColAnoMes = Table.AddColumn(ColMes, "AnoMes", each [Ano] * 100 + [MesNum], Int64.Type),
    ColTrimestre = Table.AddColumn(ColAnoMes, "Trimestre", each "T" & Text.From(Date.QuarterOfYear([Data])), type text),
    ColSituacao = Table.AddColumn(ColTrimestre, "Situacao", each if Date.EndOfMonth([Data]) <= DataBase then "Realizado" else "Previsto", type text),
    ColAnoAnalise = Table.AddColumn(ColSituacao, "AnoDaAnalise", each if [Ano] = Ano then "Sim" else "Não", type text),
    ColAteMesBase = Table.AddColumn(ColAnoAnalise, "AteMesBase", each if [Ano] = Ano and [Data] <= FimMesBase then "Sim" else "Não", type text),
    ColMesBase = Table.AddColumn(ColAteMesBase, "MesBase", each if [MesInicio] = Date.StartOfMonth(DataBase) then "Sim" else "Não", type text)
in
    ColMesBase
