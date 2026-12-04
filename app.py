import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Data Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F7F9FC;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    h1, h2, h3 {
        color: #172B4D;
    }

    .hero {
        background: linear-gradient(120deg, #EAF2FF, #F4F7FF);
        padding: 32px;
        border-radius: 18px;
        border: 1px solid #DCE7FA;
        margin-bottom: 25px;
    }

    .hero-title {
        color: #173B75;
        font-size: 32px;
        font-weight: 750;
        margin-bottom: 10px;
    }

    .hero-text {
        color: #53657E;
        font-size: 16px;
    }

    .section-label {
        color: #64748B;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .info-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px;
        min-height: 125px;
    }

    .info-card h4 {
        color: #64748B;
        font-size: 14px;
        margin-bottom: 10px;
    }

    .info-card p {
        color: #173B75;
        font-size: 25px;
        font-weight: 700;
        margin: 0;
    }

    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5EAF2;
    }

    div[data-testid="stFileUploader"] {
        background-color: #FFFFFF;
        border: 1px dashed #8EACDF;
        border-radius: 14px;
        padding: 18px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #E2E8F0;
        padding: 18px;
        border-radius: 14px;
    }

    .stButton button {
        border-radius: 9px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 📊 AI Data Analyzer")
    st.caption("Your personal data analysis workspace")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Dataset Preview",
            "Data Quality",
            "Data Cleaning",
            "Statistical Analysis",
            "Data Visualization",
            "About"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### PROJECT STATUS")
    st.success("Version 1.0 · Local Application")

    st.caption("Built with Python, Streamlit and Pandas")


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="hero-title">Turn Your Data Into Insights 🚀</div>
    <div class="hero-text">
        Upload your dataset, explore its structure and discover
        meaningful information from your data.
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

if page == "Dashboard":

    st.markdown("### Welcome to your workspace")
    st.write("Start by uploading a CSV or Excel dataset.")

    st.markdown(
        '<p class="section-label">UPLOAD DATASET</p>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Drag and drop your file here or browse",
        type=["csv", "xlsx"],
        help="Supported formats: CSV and Excel (.xlsx)",
        key="dataset_uploader"
    )

    if uploaded_file is not None:

        try:
            file_content = uploaded_file.getvalue()
            file_extension = uploaded_file.name.lower().rsplit(".", 1)[-1]

            df = None

            if not file_content:
                st.error("The uploaded file is empty.")

            elif file_extension == "csv":

                df = pd.read_csv(BytesIO(file_content))

            elif file_extension == "xlsx":

                with pd.ExcelFile(
                    BytesIO(file_content),
                    engine="openpyxl"
                ) as excel_file:

                    if not excel_file.sheet_names:
                        st.error(
                            "This Excel workbook contains no worksheets."
                        )

                    else:
                        for sheet_name in excel_file.sheet_names:

                            sheet_df = pd.read_excel(
                                excel_file,
                                sheet_name=sheet_name
                            )

                            if (
                                not sheet_df.empty
                                and len(sheet_df.columns) > 0
                                and not sheet_df.dropna(how="all").empty
                            ):
                                df = sheet_df
                                break

                        if df is None:
                            st.error(
                                "No worksheet in this Excel file contains "
                                "usable data. Add column headers and at "
                                "least one non-empty row, then try again."
                            )

            else:
                st.error(
                    "Unsupported file format. Please upload a CSV or "
                    "Excel (.xlsx) file."
                )

            if df is not None:

                if df.empty or len(df.columns) == 0:

                    st.error(
                        "This file contains no usable data. "
                        "Please upload another file."
                    )

                elif df.dropna(how="all").empty:

                    st.error(
                        "This dataset contains only empty rows."
                    )

                else:

                    st.session_state["dataset"] = df
                    st.session_state["cleaned_dataset"] = df.copy()
                    st.session_state["filename"] = uploaded_file.name

                    st.success(
                        f"Successfully uploaded: {uploaded_file.name}"
                    )

        except pd.errors.EmptyDataError:

            st.error(
                "The uploaded CSV file contains no readable data."
            )

        except UnicodeDecodeError:

            st.error(
                "Unable to decode this CSV file. "
                "Please check its text encoding."
            )

        except pd.errors.ParserError:

            st.error(
                "The CSV file has an invalid structure or formatting."
            )

        except Exception:

            if uploaded_file.name.lower().endswith(".xlsx"):
                st.error(
                    "Unable to read this Excel workbook. "
                    "It may be corrupted, password-protected, or "
                    "incorrectly formatted. Please upload a valid "
                    ".xlsx file."
                )
            else:
                st.error(
                    "Unable to process this file. "
                    "It may be corrupted or incorrectly formatted."
                )

    if "dataset" in st.session_state:

        df = st.session_state["dataset"]

        st.divider()

        st.markdown("### 📈 Dataset Overview")

        st.caption(
            f"Current file: {st.session_state['filename']}"
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Rows", f"{df.shape[0]:,}")

        with col2:
            st.metric("Total Columns", f"{df.shape[1]:,}")

        with col3:
            st.metric(
                "Missing Values",
                f"{df.isna().sum().sum():,}"
            )

        with col4:
            st.metric(
                "Duplicate Rows",
                f"{df.duplicated().sum():,}"
            )

        st.markdown("### 🔍 Quick Preview")

        st.dataframe(
            df.head(10),
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Explore the other sections to analyze your dataset."
        )

    else:

        st.divider()

        st.markdown(
            "### What can you do with this application?"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div class="info-card">
                <h4>📁 Dataset Overview</h4>
                <p>Explore your data</p>
                <small>Understand rows, columns and data types.</small>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="info-card">
                <h4>🛡️ Data Quality</h4>
                <p>Find data issues</p>
                <small>Identify missing values and duplicates.</small>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class="info-card">
                <h4>📊 Visual Analytics</h4>
                <p>Discover patterns</p>
                <small>Create charts and explore your data.</small>
            </div>
            """, unsafe_allow_html=True)


# --------------------------------------------------
# DATASET PREVIEW PAGE
# --------------------------------------------------

elif page == "Dataset Preview":

    st.markdown("### 📋 Dataset Preview")

    if "dataset" not in st.session_state:

        st.warning(
            "Please upload a dataset from the Dashboard first."
        )

    else:

        original_df = st.session_state["dataset"]

        if "cleaned_dataset" not in st.session_state:
            st.session_state["cleaned_dataset"] = original_df.copy()

        cleaned_df = st.session_state["cleaned_dataset"]

        # --------------------------------------------------
        # ORIGINAL DATASET
        # --------------------------------------------------

        st.markdown("#### Original Uploaded Dataset")

        st.caption(
            "This is the original dataset. Cleaning operations do not "
            "change this version."
        )

        st.dataframe(
            original_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.markdown("#### 📥 Download Original Dataset")

        st.write(
            "Download the dataset exactly as it was uploaded."
        )

        original_csv = original_df.to_csv(
            index=False
        ).encode("utf-8")

        original_excel_buffer = BytesIO()

        original_df.to_excel(
            original_excel_buffer,
            index=False,
            engine="openpyxl"
        )

        original_excel = original_excel_buffer.getvalue()

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                label="📄 Download Original CSV",
                data=original_csv,
                file_name="original_dataset.csv",
                mime="text/csv",
                use_container_width=True,
                key="download_original_csv"
            )

        with col2:

            st.download_button(
                label="📊 Download Original Excel",
                data=original_excel,
                file_name="original_dataset.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="download_original_excel"
            )

        # --------------------------------------------------
        # CLEANED DATASET
        # --------------------------------------------------

        st.divider()

        st.markdown("#### 🧹 Cleaned Dataset")

        st.write(
            "This version includes all cleaning, filtering, sorting "
            "and transformation changes applied in the Data Cleaning page."
        )

        cleaned_col1, cleaned_col2, cleaned_col3 = st.columns(3)

        cleaned_col1.metric(
            "Original Rows",
            f"{len(original_df):,}"
        )

        cleaned_col2.metric(
            "Cleaned Rows",
            f"{len(cleaned_df):,}"
        )

        cleaned_col3.metric(
            "Cleaned Columns",
            f"{len(cleaned_df.columns):,}"
        )

        st.dataframe(
            cleaned_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.markdown("#### 📥 Download Cleaned Dataset")

        st.write(
            "Export your cleaned working dataset in CSV or Excel format."
        )

        cleaned_csv = cleaned_df.to_csv(
            index=False
        ).encode("utf-8")

        cleaned_excel_buffer = BytesIO()

        cleaned_df.to_excel(
            cleaned_excel_buffer,
            index=False,
            engine="openpyxl"
        )

        cleaned_excel = cleaned_excel_buffer.getvalue()

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                label="📄 Download Cleaned CSV",
                data=cleaned_csv,
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                use_container_width=True,
                key="download_cleaned_csv"
            )

        with col2:

            st.download_button(
                label="📊 Download Cleaned Excel",
                data=cleaned_excel,
                file_name="cleaned_dataset.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="download_cleaned_excel"
            )


# --------------------------------------------------
# DATA QUALITY PAGE
# --------------------------------------------------

elif page == "Data Quality":

    st.markdown("### 🛡️ Data Quality Analysis")

    st.write(
        "Identify missing values, duplicates and column data types."
    )

    if "dataset" not in st.session_state:

        st.warning(
            "Please upload a dataset from the Dashboard first."
        )

    else:

        df = st.session_state["dataset"]

        total_missing = int(df.isna().sum().sum())
        total_duplicates = int(df.duplicated().sum())
        total_cells = df.shape[0] * df.shape[1]

        completeness = (
            ((total_cells - total_missing) / total_cells) * 100
            if total_cells > 0 else 100
        )

        st.markdown("#### Quality Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Missing Values", total_missing)
        col2.metric("Duplicate Rows", total_duplicates)

        col3.metric(
            "Data Completeness",
            f"{completeness:.1f}%"
        )

        st.divider()

        st.markdown("#### Column-wise Quality Report")

        quality_report = pd.DataFrame({
            "Column Name": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isna().sum().values,
            "Missing Percentage": (
                df.isna().mean().values * 100
            ).round(2),
            "Unique Values": df.nunique(dropna=True).values
        })

        st.dataframe(
            quality_report,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.markdown("#### Missing Values Visualization")

        missing_data = df.isna().sum()
        missing_data = missing_data[missing_data > 0]

        if not missing_data.empty:

            missing_chart = pd.DataFrame({
                "Column": missing_data.index,
                "Missing Values": missing_data.values
            })

            fig = px.bar(
                missing_chart,
                x="Column",
                y="Missing Values",
                color="Missing Values",
                title="Missing Values by Column",
                text="Missing Values",
                color_continuous_scale="Blues"
            )

            fig.update_layout(
                template="plotly_white",
                title_x=0.5
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.success("No missing values found!")

        st.divider()

        st.markdown("#### Duplicate Records")

        if total_duplicates > 0:

            st.warning(
                f"Found {total_duplicates} duplicate rows in your dataset."
            )

            duplicate_rows = df[df.duplicated(keep=False)]

            st.dataframe(
                duplicate_rows,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success("No duplicate rows found!")

        st.divider()

        csv_report = quality_report.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download Quality Report",
            data=csv_report,
            file_name="data_quality_report.csv",
            mime="text/csv"
        )


# --------------------------------------------------
# DATA CLEANING PAGE
# --------------------------------------------------

elif page == "Data Cleaning":

    st.markdown("### 🧹 Data Cleaning & Preprocessing")
    st.write(
        "Clean and transform your dataset while keeping "
        "your original uploaded dataset unchanged."
    )

    if "dataset" not in st.session_state:

        st.warning("Please upload a dataset from the Dashboard first.")

    else:

        if "cleaned_dataset" not in st.session_state:
            st.session_state["cleaned_dataset"] = (
                st.session_state["dataset"].copy()
            )

        original_df = st.session_state["dataset"]
        cleaned_df = st.session_state["cleaned_dataset"]

        st.markdown("#### Dataset status")

        col1, col2, col3 = st.columns(3)

        col1.metric("Original Rows", f"{len(original_df):,}")
        col2.metric("Current Rows", f"{len(cleaned_df):,}")
        col3.metric(
            "Duplicate Rows",
            f"{int(cleaned_df.duplicated().sum()):,}"
        )

        st.divider()

        # --------------------------------------------------
        # 1. REMOVE DUPLICATE ROWS
        # --------------------------------------------------

        st.markdown("#### 1. Remove Duplicate Rows")

        duplicate_count = int(cleaned_df.duplicated().sum())

        if duplicate_count > 0:

            st.warning(
                f"Found {duplicate_count:,} duplicate row(s) "
                "in the current working dataset."
            )

            st.caption(
                "Preview of duplicate records (including their first occurrence):"
            )

            st.dataframe(
                cleaned_df[cleaned_df.duplicated(keep=False)],
                use_container_width=True,
                hide_index=True
            )

            if st.button(
                "Remove Duplicate Rows",
                type="primary",
                key="remove_duplicates_button"
            ):

                before_rows = len(cleaned_df)

                cleaned_df = (
                    cleaned_df.drop_duplicates()
                    .reset_index(drop=True)
                )

                st.session_state["cleaned_dataset"] = cleaned_df

                removed_rows = before_rows - len(cleaned_df)

                st.success(
                    f"Successfully removed {removed_rows:,} duplicate row(s)."
                )

                st.rerun()

        else:

            st.success(
                "No duplicate rows found in the current working dataset."
            )

        # --------------------------------------------------
        # 2. HANDLE MISSING VALUES
        # --------------------------------------------------

        st.divider()
        st.markdown("#### 2. Handle Missing Values")

        cleaned_df = st.session_state["cleaned_dataset"]

        total_missing = int(cleaned_df.isna().sum().sum())

        missing_col1, missing_col2 = st.columns(2)

        missing_col1.metric(
            "Missing Values Remaining",
            f"{total_missing:,}"
        )

        missing_col2.metric(
            "Columns With Missing Values",
            f"{int((cleaned_df.isna().sum() > 0).sum()):,}"
        )

        if total_missing == 0:

            st.success(
                "No missing values found in the current working dataset."
            )

        else:

            missing_summary = pd.DataFrame({
                "Column": cleaned_df.columns,
                "Missing Values": cleaned_df.isna().sum().values,
                "Missing Percentage": (
                    cleaned_df.isna().mean().values * 100
                ).round(2)
            })

            missing_summary = missing_summary[
                missing_summary["Missing Values"] > 0
            ]

            st.markdown("##### Missing values by column")

            st.dataframe(
                missing_summary,
                use_container_width=True,
                hide_index=True
            )

            st.markdown(
                "##### Option A: Remove rows with missing values"
            )

            st.caption(
                "This removes every row that contains at least one missing "
                "cell from the current working dataset."
            )

            rows_with_missing = int(
                cleaned_df.isna().any(axis=1).sum()
            )

            st.write(
                f"Rows that would be removed: **{rows_with_missing:,}**"
            )

            if st.button(
                "Remove Rows With Missing Values",
                key="remove_missing_rows_button"
            ):

                before_rows = len(cleaned_df)

                updated_df = (
                    cleaned_df.dropna()
                    .reset_index(drop=True)
                )

                removed_rows = before_rows - len(updated_df)

                st.session_state["cleaned_dataset"] = updated_df

                st.success(
                    f"Removed {removed_rows:,} row(s) containing missing values."
                )

                st.rerun()

            st.markdown(
                "##### Option B: Fill missing values in one column"
            )

            columns_with_missing = missing_summary["Column"].tolist()

            selected_missing_column = st.selectbox(
                "Select a column",
                columns_with_missing,
                key="missing_value_column"
            )

            selected_series = st.session_state["cleaned_dataset"][
                selected_missing_column
            ]

            selected_missing_count = int(selected_series.isna().sum())

            if pd.api.types.is_numeric_dtype(selected_series):
                fill_options = ["Mean", "Median", "Mode"]
            else:
                fill_options = ["Mode"]

            fill_strategy = st.selectbox(
                "Choose a filling method",
                fill_options,
                key="missing_value_strategy"
            )

            st.caption(
                f"Missing cells in {selected_missing_column}: "
                f"{selected_missing_count:,}"
            )

            if st.button(
                "Fill Missing Values",
                type="primary",
                key="fill_missing_values_button"
            ):

                working_df = (
                    st.session_state["cleaned_dataset"].copy()
                )

                column_data = working_df[selected_missing_column]

                if fill_strategy == "Mean":
                    fill_value = column_data.mean()

                elif fill_strategy == "Median":
                    fill_value = column_data.median()

                else:

                    available_modes = column_data.mode(dropna=True)

                    fill_value = (
                        available_modes.iloc[0]
                        if not available_modes.empty
                        else None
                    )

                if fill_value is None or pd.isna(fill_value):

                    st.error(
                        "This column has no available non-missing value "
                        "to calculate a fill value. Choose another column "
                        "or remove rows with missing values."
                    )

                else:

                    working_df[selected_missing_column] = (
                        column_data.fillna(fill_value)
                    )

                    st.session_state["cleaned_dataset"] = working_df

                    st.success(
                        f"Filled {selected_missing_count:,} missing value(s) "
                        f"in '{selected_missing_column}' using "
                        f"{fill_strategy.lower()} ({fill_value})."
                    )

                    st.rerun()

        # --------------------------------------------------
        # 3. RENAME COLUMNS
        # --------------------------------------------------

        st.divider()
        st.markdown("#### 3. Rename Columns")

        st.write(
            "Give columns clearer names. This change applies only to the "
            "working dataset; your original uploaded dataset remains unchanged."
        )

        current_columns = (
            st.session_state["cleaned_dataset"].columns.tolist()
        )

        if not current_columns:

            st.info("There are no columns available to rename.")

        else:

            selected_rename_column = st.selectbox(
                "Select a column to rename",
                current_columns,
                key="rename_column_select"
            )

            new_column_name = st.text_input(
                "Enter the new column name",
                key="rename_column_new_name",
                placeholder="Example: Employee_Name"
            )

            if st.button(
                "Rename Column",
                type="primary",
                key="rename_column_button"
            ):

                cleaned_working_df = (
                    st.session_state["cleaned_dataset"].copy()
                )

                proposed_name = new_column_name.strip()

                if not proposed_name:

                    st.error("Column name cannot be empty.")

                elif proposed_name == selected_rename_column:

                    st.info(
                        "The new name is the same as the current column name."
                    )

                elif proposed_name in cleaned_working_df.columns:

                    st.error(
                        f"A column named '{proposed_name}' already exists. "
                        "Choose a different name."
                    )

                else:

                    cleaned_working_df = cleaned_working_df.rename(
                        columns={
                            selected_rename_column: proposed_name
                        }
                    )

                    st.session_state["cleaned_dataset"] = (
                        cleaned_working_df
                    )

                    st.success(
                        f"Successfully renamed '{selected_rename_column}' "
                        f"to '{proposed_name}'."
                    )

                    st.rerun()

        # --------------------------------------------------
        # 4. DROP COLUMNS
        # --------------------------------------------------

        st.divider()
        st.markdown("#### 4. Drop Columns")

        st.write(
            "Remove columns that are not needed from the working dataset. "
            "Your original uploaded dataset will remain unchanged."
        )

        current_columns_for_drop = (
            st.session_state["cleaned_dataset"].columns.tolist()
        )

        if len(current_columns_for_drop) <= 1:

            st.info(
                "At least one column must remain in the dataset. "
                "No more columns can be removed."
            )

        else:

            columns_to_drop = st.multiselect(
                "Select column(s) to remove",
                options=current_columns_for_drop,
                key="drop_columns_select",
                help="You can select more than one column."
            )

            if st.button(
                "Drop Selected Columns",
                type="primary",
                key="drop_selected_columns_button"
            ):

                if not columns_to_drop:

                    st.warning(
                        "Please select at least one column to remove."
                    )

                elif len(columns_to_drop) >= len(current_columns_for_drop):

                    st.error(
                        "You cannot remove every column. "
                        "At least one column must remain."
                    )

                else:

                    cleaned_working_df = (
                        st.session_state["cleaned_dataset"].drop(
                            columns=columns_to_drop
                        )
                    )

                    st.session_state["cleaned_dataset"] = (
                        cleaned_working_df
                    )

                    st.success(
                        "Successfully removed "
                        f"{len(columns_to_drop)} column(s): "
                        f"{', '.join(columns_to_drop)}."
                    )

                    st.rerun()

        # --------------------------------------------------
        # 5. CHANGE DATA TYPES
        # --------------------------------------------------

        st.divider()
        st.markdown("#### 5. Change Data Types")

        st.write(
            "Convert a column into text, numeric or date/time format. "
            "These changes apply only to your working dataset."
        )

        current_working_df = st.session_state["cleaned_dataset"]

        available_columns = current_working_df.columns.tolist()

        if not available_columns:

            st.info(
                "No columns are available for data type conversion."
            )

        else:

            selected_type_column = st.selectbox(
                "Select a column",
                available_columns,
                key="change_dtype_column"
            )

            current_dtype = str(
                current_working_df[selected_type_column].dtype
            )

            st.info(
                f"Current data type of '{selected_type_column}': "
                f"**{current_dtype}**"
            )

            target_data_type = st.selectbox(
                "Choose the target data type",
                [
                    "Text (string)",
                    "Numeric",
                    "Date / Time"
                ],
                key="change_dtype_target"
            )

            st.caption(
                "Note: Invalid numeric or date/time values will become "
                "missing values (NaN/NaT). Check the conversion summary "
                "before continuing with other cleaning operations."
            )

            if st.button(
                "Convert Data Type",
                type="primary",
                key="convert_data_type_button"
            ):

                working_df = (
                    st.session_state["cleaned_dataset"].copy()
                )

                original_column = working_df[selected_type_column]

                original_non_missing = int(
                    original_column.notna().sum()
                )

                try:

                    if target_data_type == "Text (string)":

                        converted_column = (
                            original_column.astype("string")
                        )

                    elif target_data_type == "Numeric":

                        converted_column = pd.to_numeric(
                            original_column,
                            errors="coerce"
                        )

                    else:

                        converted_column = pd.to_datetime(
                            original_column,
                            errors="coerce"
                        )

                    invalid_conversions = int(
                        (
                            original_column.notna()
                            & converted_column.isna()
                        ).sum()
                    )

                    working_df[selected_type_column] = converted_column

                    st.session_state["cleaned_dataset"] = working_df

                    new_dtype = str(
                        converted_column.dtype
                    )

                    st.success(
                        f"Successfully converted '{selected_type_column}' "
                        f"to {target_data_type}."
                    )

                    result_col1, result_col2, result_col3 = st.columns(3)

                    result_col1.metric(
                        "Previous Data Type",
                        current_dtype
                    )

                    result_col2.metric(
                        "New Data Type",
                        new_dtype
                    )

                    result_col3.metric(
                        "Invalid Conversions",
                        invalid_conversions
                    )

                    if invalid_conversions > 0:

                        st.warning(
                            f"{invalid_conversions:,} value(s) could not "
                            "be converted and have been changed to missing "
                            "values. You can handle these in the "
                            "Missing Values section."
                        )

                    else:

                        st.info(
                            f"All {original_non_missing:,} non-missing "
                            "value(s) were converted successfully."
                        )

                    st.rerun()

                except Exception as error:

                    st.error(
                        "The data type conversion could not be completed. "
                        f"Error: {error}"
                    )

        # --------------------------------------------------
        # 6. FILTER ROWS
        # --------------------------------------------------

        st.divider()
        st.markdown("#### 6. Filter Rows")

        st.write(
            "Filter your working dataset using conditions. "
            "Preview matching rows before applying the filter."
        )

        current_working_df = st.session_state["cleaned_dataset"]
        filter_columns = current_working_df.columns.tolist()

        if current_working_df.empty:

            st.info(
                "The working dataset has no rows available to filter."
            )

        elif not filter_columns:

            st.info("No columns are available for filtering.")

        else:

            filter_column = st.selectbox(
                "Select a column to filter",
                filter_columns,
                key="filter_column_select"
            )

            filter_series = current_working_df[filter_column]

            is_numeric = pd.api.types.is_numeric_dtype(filter_series)
            is_datetime = pd.api.types.is_datetime64_any_dtype(
                filter_series
            )

            if is_numeric:

                filter_conditions = [
                    "Equals",
                    "Not Equals",
                    "Greater Than",
                    "Greater Than or Equal",
                    "Less Than",
                    "Less Than or Equal",
                    "Is Missing",
                    "Is Not Missing"
                ]

            elif is_datetime:

                filter_conditions = [
                    "Equals",
                    "Not Equals",
                    "After",
                    "Before",
                    "Is Missing",
                    "Is Not Missing"
                ]

            else:

                filter_conditions = [
                    "Equals",
                    "Not Equals",
                    "Contains",
                    "Does Not Contain",
                    "Begins With",
                    "Ends With",
                    "Is Missing",
                    "Is Not Missing"
                ]

            filter_condition = st.selectbox(
                "Choose a condition",
                filter_conditions,
                key="filter_condition_select"
            )

            value_not_required = filter_condition in [
                "Is Missing",
                "Is Not Missing"
            ]

            filter_value = None

            if not value_not_required:

                filter_value = st.text_input(
                    "Enter the value",
                    key="filter_value_input",
                    placeholder="Enter a value to filter"
                )

            filtered_preview = None
            filter_error = None

            try:

                if filter_condition == "Is Missing":

                    filter_mask = filter_series.isna()

                elif filter_condition == "Is Not Missing":

                    filter_mask = filter_series.notna()

                elif filter_value is None or not filter_value.strip():

                    filter_error = (
                        "Enter a value before previewing the filter."
                    )

                elif is_numeric:

                    comparison_value = pd.to_numeric(
                        filter_value,
                        errors="raise"
                    )

                    if filter_condition == "Equals":
                        filter_mask = filter_series == comparison_value

                    elif filter_condition == "Not Equals":
                        filter_mask = filter_series != comparison_value

                    elif filter_condition == "Greater Than":
                        filter_mask = filter_series > comparison_value

                    elif filter_condition == "Greater Than or Equal":
                        filter_mask = filter_series >= comparison_value

                    elif filter_condition == "Less Than":
                        filter_mask = filter_series < comparison_value

                    else:
                        filter_mask = filter_series <= comparison_value

                elif is_datetime:

                    comparison_value = pd.to_datetime(
                        filter_value,
                        errors="raise"
                    )

                    if filter_condition == "Equals":
                        filter_mask = filter_series == comparison_value

                    elif filter_condition == "Not Equals":
                        filter_mask = filter_series != comparison_value

                    elif filter_condition == "After":
                        filter_mask = filter_series > comparison_value

                    else:
                        filter_mask = filter_series < comparison_value

                else:

                    text_series = filter_series.astype("string")

                    if filter_condition == "Equals":

                        filter_mask = (
                            text_series.str.lower()
                            == filter_value.lower()
                        )

                    elif filter_condition == "Not Equals":

                        filter_mask = (
                            text_series.str.lower()
                            != filter_value.lower()
                        )

                    elif filter_condition == "Contains":

                        filter_mask = text_series.str.contains(
                            filter_value,
                            case=False,
                            na=False,
                            regex=False
                        )

                    elif filter_condition == "Does Not Contain":

                        filter_mask = ~text_series.str.contains(
                            filter_value,
                            case=False,
                            na=False,
                            regex=False
                        )

                    elif filter_condition == "Begins With":

                        filter_mask = text_series.str.lower().str.startswith(
                            filter_value.lower(),
                            na=False
                        )

                    else:

                        filter_mask = text_series.str.lower().str.endswith(
                            filter_value.lower(),
                            na=False
                        )

                if filter_error is None:

                    filtered_preview = current_working_df[
                        filter_mask.fillna(False)
                    ]

            except (ValueError, TypeError):

                filter_error = (
                    "Invalid filter value. Enter a value that matches "
                    "the selected column's data type."
                )

            except Exception as error:

                filter_error = f"Unable to apply this filter: {error}"

            if filter_error:

                st.warning(filter_error)

            elif filtered_preview is not None:

                st.markdown("##### Filter Preview")

                preview_col1, preview_col2 = st.columns(2)

                preview_col1.metric(
                    "Matching Rows",
                    f"{len(filtered_preview):,}"
                )

                preview_col2.metric(
                    "Rows That Will Be Removed",
                    f"{len(current_working_df) - len(filtered_preview):,}"
                )

                st.dataframe(
                    filtered_preview.head(20),
                    use_container_width=True,
                    hide_index=True
                )

                if len(filtered_preview) == 0:

                    st.warning(
                        "No rows match this condition. "
                        "The filter cannot be applied because at least "
                        "one row must remain."
                    )

                elif st.button(
                    "Apply Filter",
                    type="primary",
                    key="apply_filter_button"
                ):

                    st.session_state["cleaned_dataset"] = (
                        filtered_preview.reset_index(drop=True).copy()
                    )

                    st.success(
                        f"Filter applied successfully. "
                        f"{len(current_working_df) - len(filtered_preview):,} "
                        "non-matching row(s) removed."
                    )

                    st.rerun()

        # --------------------------------------------------
        # 7. SORT DATA
        # --------------------------------------------------

        st.divider()
        st.markdown("#### 7. Sort Data")

        st.write(
            "Arrange your working dataset based on a selected column."
        )

        current_working_df = st.session_state["cleaned_dataset"]

        if current_working_df.empty:

            st.info("No rows are available for sorting.")

        elif len(current_working_df.columns) == 0:

            st.info("No columns are available for sorting.")

        else:

            sort_column = st.selectbox(
                "Select a column to sort",
                current_working_df.columns.tolist(),
                key="sort_column_select"
            )

            sort_order = st.radio(
                "Choose sorting order",
                ["Ascending", "Descending"],
                horizontal=True,
                key="sort_order_select"
            )

            if st.button(
                "Sort Dataset",
                type="primary",
                key="sort_dataset_button"
            ):

                try:

                    sorted_df = (
                        st.session_state["cleaned_dataset"]
                        .sort_values(
                            by=sort_column,
                            ascending=(sort_order == "Ascending"),
                            na_position="last",
                            kind="stable"
                        )
                        .reset_index(drop=True)
                    )

                    st.session_state["cleaned_dataset"] = sorted_df

                    st.success(
                        f"Dataset successfully sorted by "
                        f"'{sort_column}' in {sort_order.lower()} order."
                    )

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to sort the dataset: {error}"
                    )

        # --------------------------------------------------
        # CURRENT WORKING DATASET PREVIEW AND RESET
        # --------------------------------------------------

        st.divider()
        st.markdown("#### Current Working Dataset Preview")

        st.dataframe(
            st.session_state["cleaned_dataset"].head(20),
            use_container_width=True,
            hide_index=True
        )

        if st.button(
            "Reset Cleaning Changes",
            key="reset_cleaning_button"
        ):

            st.session_state["cleaned_dataset"] = original_df.copy()

            st.success(
                "Cleaning changes have been reset. "
                "The original dataset is unchanged."
            )

            st.rerun()


# --------------------------------------------------
# STATISTICAL ANALYSIS PAGE
# --------------------------------------------------

elif page == "Statistical Analysis":

    st.markdown("### 📊 Statistical Analysis")

    st.write(
        "Understand numerical and categorical information "
        "in your uploaded dataset."
    )

    if "dataset" not in st.session_state:

        st.warning(
            "Please upload a dataset from the Dashboard first."
        )

    else:

        df = st.session_state["dataset"]

        numerical_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_columns = df.select_dtypes(
            exclude="number"
        ).columns.tolist()

        st.markdown("#### Dataset Statistics")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Numerical Columns",
            len(numerical_columns)
        )

        col2.metric(
            "Categorical Columns",
            len(categorical_columns)
        )

        col3.metric(
            "Total Columns",
            len(df.columns)
        )

        st.divider()

        st.markdown("#### Numerical Column Statistics")

        if numerical_columns:

            numeric_df = df[numerical_columns]

            statistics = pd.DataFrame({
                "Column": numerical_columns,
                "Count": numeric_df.count().values,
                "Mean": numeric_df.mean().round(2).values,
                "Median": numeric_df.median().round(2).values,
                "Mode": [
                    (
                        numeric_df[column].mode().iloc[0]
                        if not numeric_df[column].mode().empty
                        else None
                    )
                    for column in numerical_columns
                ],
                "Standard Deviation": numeric_df.std().round(2).values,
                "Minimum": numeric_df.min().values,
                "Maximum": numeric_df.max().values
            })

            st.dataframe(
                statistics,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("#### Explore an Individual Column")

            selected_column = st.selectbox(
                "Select a numerical column",
                numerical_columns
            )

            selected_data = df[selected_column].dropna()

            if not selected_data.empty:

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Mean",
                    f"{selected_data.mean():,.2f}"
                )

                col2.metric(
                    "Median",
                    f"{selected_data.median():,.2f}"
                )

                col3.metric(
                    "Standard Deviation",
                    (
                        f"{selected_data.std():,.2f}"
                        if len(selected_data) > 1
                        else "N/A"
                    )
                )

                st.write(
                    f"Minimum: **{selected_data.min():,.2f}**"
                )

                st.write(
                    f"Maximum: **{selected_data.max():,.2f}**"
                )

            else:

                st.info(
                    "This column has no valid numerical values."
                )

            statistics_csv = statistics.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Download Statistical Report",
                data=statistics_csv,
                file_name="statistical_report.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "No numerical columns were detected in this dataset."
            )

        st.divider()

        st.markdown("#### Categorical Column Analysis")

        if categorical_columns:

            selected_category = st.selectbox(
                "Select a categorical column",
                categorical_columns
            )

            category_counts = (
                df[selected_category]
                .fillna("(Missing)")
                .astype(str)
                .value_counts()
                .reset_index()
            )

            category_counts.columns = [
                "Category",
                "Frequency"
            ]

            st.dataframe(
                category_counts,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No categorical columns were detected in this dataset."
            )


# --------------------------------------------------
# DATA VISUALIZATION PAGE
# --------------------------------------------------

elif page == "Data Visualization":

    st.markdown("### 📊 Interactive Data Visualization")

    st.write(
        "Create interactive charts using your uploaded dataset."
    )

    if "dataset" not in st.session_state:

        st.warning(
            "Please upload a dataset from the Dashboard first."
        )

    else:

        df = st.session_state["dataset"]

        if df.empty or len(df.columns) == 0:

            st.warning(
                "Your dataset is empty. Upload a dataset containing data."
            )

        else:

            numerical_columns = df.select_dtypes(
                include="number"
            ).columns.tolist()

            st.markdown("#### Choose Your Chart")

            chart_type = st.selectbox(
                "Select visualization type",
                [
                    "Histogram",
                    "Bar Chart",
                    "Scatter Plot",
                    "Line Chart",
                    "Pie Chart"
                ]
            )

            fig = None

            if chart_type == "Histogram":

                if numerical_columns:

                    selected_column = st.selectbox(
                        "Select numerical column",
                        numerical_columns,
                        key="hist_column"
                    )

                    values = df[selected_column].dropna()

                    if not values.empty:

                        fig = px.histogram(
                            df,
                            x=selected_column,
                            title=f"Distribution of {selected_column}",
                            color_discrete_sequence=["#2563EB"]
                        )

                    else:

                        st.info(
                            "This column contains no valid numerical values."
                        )

                else:

                    st.info(
                        "No numerical columns available for a histogram."
                    )

            elif chart_type == "Bar Chart":

                selected_column = st.selectbox(
                    "Select column for category comparison",
                    df.columns.tolist(),
                    key="bar_column"
                )

                bar_data = (
                    df[selected_column]
                    .fillna("(Missing)")
                    .astype(str)
                    .value_counts()
                    .reset_index()
                )

                bar_data.columns = [
                    "Category",
                    "Frequency"
                ]

                fig = px.bar(
                    bar_data,
                    x="Category",
                    y="Frequency",
                    title=f"Frequency of {selected_column}",
                    color="Frequency",
                    color_continuous_scale="Blues",
                    text="Frequency"
                )

            elif chart_type == "Scatter Plot":

                if len(numerical_columns) >= 2:

                    col1, col2 = st.columns(2)

                    with col1:

                        x_column = st.selectbox(
                            "Select X-axis",
                            numerical_columns,
                            key="scatter_x"
                        )

                    with col2:

                        y_options = [
                            col for col in numerical_columns
                            if col != x_column
                        ]

                        y_column = st.selectbox(
                            "Select Y-axis",
                            y_options,
                            key="scatter_y"
                        )

                    fig = px.scatter(
                        df,
                        x=x_column,
                        y=y_column,
                        title=f"{y_column} vs {x_column}",
                        color_discrete_sequence=["#2563EB"]
                    )

                else:

                    st.info(
                        "A scatter plot requires at least two numerical columns."
                    )

            elif chart_type == "Line Chart":

                if numerical_columns:

                    col1, col2 = st.columns(2)

                    with col1:

                        x_column = st.selectbox(
                            "Select X-axis",
                            df.columns.tolist(),
                            key="line_x"
                        )

                    with col2:

                        y_column = st.selectbox(
                            "Select numerical Y-axis",
                            numerical_columns,
                            key="line_y"
                        )

                    line_data = df[
                        [x_column, y_column]
                    ].dropna()

                    if not line_data.empty:

                        line_data = line_data.sort_values(
                            by=x_column,
                            kind="stable"
                        )

                        fig = px.line(
                            line_data,
                            x=x_column,
                            y=y_column,
                            title=f"{y_column} over {x_column}",
                            markers=True
                        )

                    else:

                        st.info(
                            "No valid data available for this line chart."
                        )

                else:

                    st.info(
                        "No numerical columns available for a line chart."
                    )

            elif chart_type == "Pie Chart":

                selected_column = st.selectbox(
                    "Select category column",
                    df.columns.tolist(),
                    key="pie_column"
                )

                pie_data = (
                    df[selected_column]
                    .fillna("(Missing)")
                    .astype(str)
                    .value_counts()
                    .reset_index()
                )

                pie_data.columns = [
                    "Category",
                    "Count"
                ]

                fig = px.pie(
                    pie_data,
                    names="Category",
                    values="Count",
                    title=f"Distribution of {selected_column}",
                    hole=0.35
                )

            if fig is not None:

                fig.update_layout(
                    template="plotly_white",
                    title_x=0.5,
                    margin=dict(
                        l=20,
                        r=20,
                        t=60,
                        b=20
                    )
                )

                st.divider()

                st.markdown("#### Your Visualization")

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displaylogo": False}
                )

                st.caption(
                    "Use the chart toolbar to zoom, inspect and download "
                    "the visualization as an image where supported."
                )


# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

elif page == "About":

    st.markdown("### About AI Data Analyzer")

    st.write("""
    AI Data Analyzer is a beginner-friendly data analysis application.

    Its purpose is to help users upload datasets, inspect data,
    identify data-quality issues, calculate statistics and create
    visualizations.

    **Technology used:**
    - Python
    - Streamlit
    - Pandas
    - NumPy
    - Plotly

    **Current version:** 1.0
    """)

    st.info(
        "This application currently processes uploaded files locally. "
        "It does not use a cloud database."
    )