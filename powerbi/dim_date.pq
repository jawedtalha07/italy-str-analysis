// dim_date: one row per day, built in Power Query (Power BI "Blank query").
// Covers the first review month (Sicily, Aug 2009) to the end of next year + 1, so a
// newer snapshot's 365-day calendar always fits. Move Start back if older reviews appear.
// Related to fact_calendar_daily[date] and fact_reviews_monthly[month_start].
let
    Start = #date(2009, 1, 1),
    End = #date(Date.Year(DateTime.LocalNow()) + 2, 12, 31),
    Dates = List.Dates(Start, Duration.Days(End - Start) + 1, #duration(1, 0, 0, 0)),
    Base = Table.FromList(Dates, Splitter.SplitByNothing(), type table [date = date]),
    Year = Table.AddColumn(Base, "year", each Date.Year([date]), Int64.Type),
    MonthNum = Table.AddColumn(Year, "month_num", each Date.Month([date]), Int64.Type),
    MonthName = Table.AddColumn(MonthNum, "month_name", each Date.ToText([date], "MMM", "en-US"), type text),
    MonthStart = Table.AddColumn(MonthName, "month_start", each Date.StartOfMonth([date]), type date),
    YearMonth = Table.AddColumn(MonthStart, "year_month", each Date.ToText([date], "yyyy-MM", "en-US"), type text)
in
    YearMonth
