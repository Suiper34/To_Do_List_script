from os import makedirs, path

import pandas as pd


def to_do_list() -> None:
    """
    Simple interactive to-do list manager.
    Supports adding, viewing, deleting and marking tasks completed.
    Data is stored in './To Do List/To_Do_List.csv' with columns:
      - Tasks
      - Completed Tasks

    The function performs input validation and raises ValueError for invalid
    user inputs. File and pandas-related errors are raised as RuntimeError
    with context.
    """
    to_do_list_file: str = 'To_Do_List.csv'
    file_dir = path.join('.', 'To Do List')

    try:
        makedirs(file_dir, exist_ok=True)
    except OSError as e:
        raise RuntimeError(
            f'could not create directory "{file_dir}":', e)

    to_do_list_path: str = path.join(file_dir, to_do_list_file)

    def load_df() -> pd.DataFrame:
        """
        Load DataFrame from CSV, creating a header if file missing or empty.
        """
        if not path.isfile(to_do_list_path) or \
                path.getsize(to_do_list_path) == 0:
            df = pd.DataFrame(columns=['Tasks', 'Completed Tasks'])
            try:
                df.to_csv(to_do_list_path, index=False, encoding='utf-8')
            except Exception as e:
                raise RuntimeError(
                    'failed to create to-do list file:', e)
            return df
        try:
            df = pd.read_csv(to_do_list_path, dtype=str, keep_default_na=False)
            for column in ('Tasks', 'Completed Tasks'):
                if column not in df.columns:
                    df[column] = ''
            return df
        except Exception as e:
            raise RuntimeError('failed to read to-do list file:', e)

    def save_df(df: pd.DataFrame) -> None:
        """Save DataFrame to CSV (overwrite)."""
        try:
            df.to_csv(to_do_list_path, index=False, encoding='utf-8')
        except Exception as e:
            raise RuntimeError('failed to save to-do list file:', e)
