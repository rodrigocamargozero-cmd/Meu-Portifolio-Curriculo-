// Função: lê uma aba do kit pulando a faixa do título.
// Procura na coluna A a linha do cabeçalho (o texto "primeiraColuna"),
// fica só com as colunas de entrada (as primeiras, na quantidade de "nomes")
// e dá nomes sem acento a elas. Textos vazios viram null e perdem espaços extras.
(aba as text, primeiraColuna as text, nomes as list) as table =>
let
    Dados = Pasta{[Item = aba, Kind = "Sheet"]}[Data],
    ColunaA = List.Transform(
        Table.Column(Dados, Table.ColumnNames(Dados){0}),
        each try Text.Trim(Text.From(_)) otherwise null
    ),
    PosicaoCabecalho = List.PositionOf(ColunaA, primeiraColuna),
    Cabecalho =
        if PosicaoCabecalho < 0 then
            error Error.Record(
                "Cabeçalho não encontrado",
                "A aba " & aba & " não tem o texto '" & primeiraColuna & "' na coluna A."
            )
        else
            PosicaoCabecalho,
    Linhas = Table.Skip(Dados, Cabecalho + 1),
    Originais = List.FirstN(Table.ColumnNames(Linhas), List.Count(nomes)),
    SoEntradas = Table.SelectColumns(Linhas, Originais),
    Renomeada = Table.RenameColumns(SoEntradas, List.Zip({Originais, List.FirstN(nomes, List.Count(Originais))})),
    Limpa = Table.TransformColumns(
        Renomeada,
        {},
        each if _ is text then (if Text.Trim(_) = "" then null else Text.Trim(_)) else _
    )
in
    Limpa
