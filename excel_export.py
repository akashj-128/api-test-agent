import pandas as pd


def export_excel(
        positive,
        negative,
        boundary,
        security,
        file_name):

    with pd.ExcelWriter(file_name) as writer:

        pd.DataFrame(positive).to_excel(
            writer,
            sheet_name="Positive",
            index=False
        )

        pd.DataFrame(negative).to_excel(
            writer,
            sheet_name="Negative",
            index=False
        )

        pd.DataFrame(boundary).to_excel(
            writer,
            sheet_name="Boundary",
            index=False
        )

        pd.DataFrame(security).to_excel(
            writer,
            sheet_name="Security",
            index=False
        )