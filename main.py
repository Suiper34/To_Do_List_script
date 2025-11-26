from __future__ import annotations

from os import makedirs, path

from pandas import DataFrame, Series, read_csv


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

    def load_tasks_df() -> DataFrame:
        """
        Load DataFrame from CSV, creating a header if file missing or empty.
        """
        if not path.isfile(to_do_list_path) or \
                path.getsize(to_do_list_path) == 0:
            df = DataFrame(columns=['Tasks', 'Completed Tasks'])
            try:
                df.to_csv(to_do_list_path, index=False, encoding='utf-8')

            except Exception as e:
                raise RuntimeError(
                    f'failed to create to-do list file: {e}')

            return df

        try:
            df: DataFrame = read_csv(
                to_do_list_path, dtype=str, keep_default_na=False
            )
            for column in ('Tasks', 'Completed Tasks'):
                if column not in df.columns:
                    df[column] = ''

            return df

        except Exception as e:
            raise RuntimeError(f'failed to read to-do list file: {e}')

    def save_df(df: DataFrame) -> None:
        """Save DataFrame to CSV (overwrite)."""

        try:
            df.to_csv(to_do_list_path, index=False, encoding='utf-8')

        except Exception as e:
            raise RuntimeError(f'failed to save to-do list file: {e}')

    def normalize(text: str) -> str:
        return (text or '').strip().lower()

    def delete_task() -> None:
        """Prompt user and delete the specified task if present."""

        answer: str = input(
            '\nWanna delete a task? (y/n): ').strip().lower()
        if answer not in ('y', 'yes', 'n', 'no'):
            raise ValueError(
                'Invalid input! Enter \'y\' for yes or \'n\' for no.')

        if answer in {'n', 'no'}:
            return

        task_to_delete: str = input('\nEnter task name to delete:\n').strip()
        if not task_to_delete:
            raise ValueError('Task name must not be empty.')

        df: DataFrame = load_tasks_df()
        task: Series[str] = df['Tasks'].astype(str).str.strip().str.lower()
        matches: bool = task == normalize(task_to_delete)

        if not matches.any():
            raise ValueError(f'\'{task_to_delete}\' is not in tasks list.')

        df: DataFrame = df.loc[not matches].reset_index(drop=True)
        save_df(df)
        print(f"Deleted {task_to_delete}!")

    def complete_status() -> None:
        """Prompt user to mark a task as completed."""

        answer: str = input(
            'Would you like to mark any task as completed? (y/n): '
        ).strip().lower()

        if answer not in ('y', 'n', 'no', 'yes'):
            raise ValueError("Invalid input! Enter 'y' for yes or 'n' for no.")

        if answer in {'n', 'no'}:
            return

        task_name: str = input(
            '\nEnter the name of the task to mark as completed:\n').strip()
        if not task_name:
            raise ValueError('Task name must not be empty.')

        df: DataFrame = load_tasks_df()
        task: str = df['Tasks'].astype(str).str.strip().str.lower()
        matches: bool = task == normalize(task_name)

        if not matches.any():
            raise ValueError(f'\'{task_name}\' is not in tasks list.')
        df.loc[matches, 'Completed Tasks'] = 'Completed'
        save_df(df)
        print(f'Marked \'{task_name}\' as \'Completed\'.')

    user_preference: str = input(
        'What do you intend to do?:\n'
        " 1. Type 1 or 'add' to add task to list\n"
        " 2. Type 2 or 'view' to view all tasks in list\n"
        " 3. Type 3 or 'delete' to delete task\n"
    ).strip()

    if not user_preference:
        raise ValueError('No command entered!')

    normalized_pref: str = user_preference if user_preference.isnumeric() else\
        user_preference.lower()

    if normalized_pref not in ('1', '2', '3', 'add', 'view', 'delete'):
        raise ValueError(
            'Invalid command! Type 1 or \'add\' to add task, \
                2 or \'view\' to view tasks, 3 or \'delete\' to delete task.'
        )

    if normalized_pref in {'1', 'add'}:
        task_to_add: str = input('\nAdd task: ').strip()
        if not task_to_add:
            raise ValueError('Task should not be empty!')

        add_task: dict[str, str] = {
            'Tasks': task_to_add,
            'Completed Tasks': 'Not done'
        }

        # append new row to CSV (create file if missing)
        try:
            file_exists: bool = path.isfile(
                to_do_list_path) and path.getsize(to_do_list_path) > 0
            add_df: DataFrame = DataFrame([add_task])
            add_df.to_csv(to_do_list_path, mode='a',
                          header=not file_exists,
                          index=False, encoding='utf-8')
            print(f"Added task: {task_to_add}")

        except Exception as e:
            raise RuntimeError(f'failed to add task: {e}')

    elif normalized_pref in {'2', 'view'}:
        df: DataFrame = load_tasks_df()
        if df.empty:
            print('\nNo tasks found.')

        else:
            print('\nCurrent tasks:')
            print(df.to_string(index=False))

        complete_status()

    elif normalized_pref in {'3', 'delete'}:
        delete_task()


if __name__ == '__main__':
    to_do_list()
