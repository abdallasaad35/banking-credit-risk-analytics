// In Excel, create a blank query and replace the path with your local Status.csv.
let
    Source = Csv.Document(File.Contents("C:\portfolio\outputs\Status.csv"),[Delimiter=",",Encoding=65001]),
    Headers = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Headers,{{"segment",type text},{"clients",Int64.Type},{"defaults",Int64.Type},{"limits_ntd",Int64.Type},{"flagged_ntd",Int64.Type}}),
    Rate = Table.AddColumn(Typed,"Default rate",each [defaults]/[clients],Percentage.Type),
    Share = Table.AddColumn(Rate,"Share of defaults",each [defaults]/List.Sum(Typed[defaults]),Percentage.Type)
in
    Share
