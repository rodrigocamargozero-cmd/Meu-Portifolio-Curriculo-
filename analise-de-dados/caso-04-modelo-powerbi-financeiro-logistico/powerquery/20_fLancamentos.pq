// Colunas A a J da aba Lancamentos. Grupo, tipo, situação e datas do caixa
// são refeitos aqui, com a mesma regra da planilha.
let
    Tabela = fnLerAba(
        "Lancamentos",
        "ID",
        {"ID", "DataCompetencia", "Vencimento", "Pagamento", "Conta", "CentroCusto", "Cliente", "Placa", "Descricao", "Valor"}
    ),
    Preenchidos = Table.SelectRows(Tabela, each [Conta] <> null),
    Tipos = Table.TransformColumnTypes(
        Preenchidos,
        {
            {"ID", Int64.Type}, {"DataCompetencia", type date}, {"Vencimento", type date}, {"Pagamento", type date},
            {"Conta", type text}, {"CentroCusto", type text}, {"Cliente", type text}, {"Placa", type text},
            {"Descricao", type text}, {"Valor", Currency.Type}
        }
    ),
    DataBase = dConfig{0}[DataBase],
    ComConta = Table.NestedJoin(Tipos, {"Conta"}, dPlanoContas, {"Conta"}, "PC", JoinKind.LeftOuter),
    ColunasConta = Table.ExpandTableColumn(ComConta, "PC", {"Grupo", "AfetaCaixa"}),
    ComGrupo = Table.NestedJoin(ColunasConta, {"Grupo"}, dGrupoDRE, {"Grupo"}, "G", JoinKind.LeftOuter),
    ColunaTipo = Table.ExpandTableColumn(ComGrupo, "G", {"Tipo"}),
    MesCompetencia = Table.AddColumn(
        ColunaTipo, "MesCompetencia",
        each if [DataCompetencia] = null then null else Date.StartOfMonth([DataCompetencia]),
        type date
    ),
    Situacao = Table.AddColumn(
        MesCompetencia, "Situacao",
        each if [AfetaCaixa] = "Não" then "Sem caixa"
             else if [Pagamento] <> null then "Realizado"
             else if [Vencimento] <> null and [Vencimento] <= DataBase then "Vencido"
             else "A vencer",
        type text
    ),
    DataCaixa = Table.AddColumn(
        Situacao, "DataCaixa",
        each if [Situacao] = "Sem caixa" then null
             else if [Pagamento] <> null then [Pagamento]
             else [Vencimento],
        type date
    ),
    MesCaixa = Table.AddColumn(
        DataCaixa, "MesCaixa",
        each if [DataCaixa] = null then null else Date.StartOfMonth([DataCaixa]),
        type date
    ),
    PrazoDias = Table.AddColumn(
        MesCaixa, "PrazoDias",
        each if [Pagamento] = null or [DataCompetencia] = null then null else Duration.Days([Pagamento] - [DataCompetencia]),
        Int64.Type
    ),
    ValorXPrazo = Table.AddColumn(
        PrazoDias, "ValorXPrazo",
        each if [PrazoDias] = null then null else [PrazoDias] * [Valor],
        type number
    ),
    TiposFinais = Table.TransformColumnTypes(ValorXPrazo, {{"Grupo", type text}, {"AfetaCaixa", type text}, {"Tipo", type text}})
in
    TiposFinais
