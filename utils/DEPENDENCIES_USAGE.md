# Dependency Installation Guide

This guide describes how to:

1. Install Poetry on Windows and Linux.
2. Create the project environment.
3. Activate the project environment.
4. Register the project environment as a Jupyter kernel in VS Code.
5. Update and add dependencies.

The project uses Poetry. The file `poetry.lock` was created with Poetry 2.5.1.

---

## 1. Requirements

The project supports Python 3.11 and Python 3.12 only. Python 3.10 and Python 3.13 or later are not supported.

NOTE: The file `.python-version` contains the word `system`. Poetry does not use this file for the project environment. Use the `poetry env use` command in section 3 to select a supported interpreter.

---

## 2. Install Poetry

Use the official installer. Do not install Poetry with `pip` into your global Python.

### 2.1 Linux

1. Open a terminal.
2. Run the installer:

   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

3. Add the Poetry folder to the `PATH` variable. Add this line to `~/.bashrc` or `~/.zshrc`:

   ```bash
   export PATH="$HOME/.local/bin:$PATH"
   ```

4. Close the terminal and open a new terminal.
5. Check the installation:

   ```bash
   poetry --version
   ```

### 2.2 Windows

1. Open PowerShell. Do not open PowerShell as Administrator.
2. Run the installer:

   ```powershell
   (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
   ```

3. The installer shows the folder that contains `poetry.exe`. For most users, this folder is:

   ```text
   %APPDATA%\Python\Scripts
   ```

4. Add that folder to your user `PATH`:
   1. Open **Start** and search for **Edit the system environment variables**.
   2. Select **Environment Variables**.
   3. Under **User variables**, select **Path**, then select **Edit**.
   4. Select **New**, then type the folder path from step 3.
   5. Select **OK** in each window.
5. Close PowerShell and open a new PowerShell window.
6. Check the installation:

   ```powershell
   poetry --version
   ```

CAUTION: If PowerShell blocks scripts, run this command once. It allows scripts that you create on your computer:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 2.3 Configure Poetry (both systems)

Set Poetry to create the environment in the project folder, as `.venv`. VS Code finds this folder automatically.

```bash
poetry config virtualenvs.in-project true
```

Check the setting:

```bash
poetry config virtualenvs.in-project
```

The result must be `true`.

---

## 3. Create the Project Environment

1. Open a terminal in the project root folder. This folder contains `pyproject.toml`.
2. Select the Python interpreter. Use Python 3.11 or 3.12:

   ```bash
   poetry env use python3.11
   ```

   On Windows, use:

   ```powershell
   poetry env use 3.11
   ```

   If Python 3.11 is not installed, use `python3.12` on Linux, or `3.12` on Windows.

3. Install all dependencies. This command also installs the `dev` group, which includes `ipykernel`, `pytest`, `ruff`, and `ipython`:

   ```bash
   poetry install
   ```

4. Check the environment:

   ```bash
   poetry env info
   ```

   The line `Path` must show a folder inside the project, for example `.../PA_mod6_G4/.venv`.

NOTE: To install only the runtime dependencies, without the `dev` group, run:

```bash
poetry install --only main
```

WARNING: The environment does not include `ipykernel` after `poetry install --only main`. You cannot use Jupyter notebooks with this environment.

---

## 4. Activate the Project Environment

You can run commands in the environment without activation. Put `poetry run` before the command:

```bash
poetry run python scripts/data_acquisition/main.py
poetry run pytest -q
poetry run dvc pull
```

To activate the environment in the shell, use the commands below.

### 4.1 Linux and macOS

```bash
source .venv/bin/activate
```

### 4.2 Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4.3 Windows Command Prompt

```bat
.venv\Scripts\activate.bat
```

Check that the environment is active. The Python path must point to `.venv`:

```bash
which python        # Linux and macOS
```

```powershell
Get-Command python  # Windows PowerShell
```

To leave the environment, run:

```bash
deactivate
```

NOTE: Poetry 2.x does not include the `poetry shell` command by default. Use the activation commands above.

---

## 5. Register the Environment as a Jupyter Kernel

The `ipykernel` package lets Jupyter use the project environment. Register the kernel once for each computer.

1. Run this command in the project root:

   ```bash
   poetry run python -m ipykernel install --user --name care-sound-monitor --display-name "Python (care-sound-monitor)"
   ```

2. Check that the kernel is registered:

   ```bash
   poetry run jupyter kernelspec list
   ```

   The list must include `care-sound-monitor`.

NOTE: The `--user` option stores the kernel in your user folder. It does not change other projects.

### 5.1 VS Code

1. Install these extensions:
   - **Python** (Microsoft)
   - **Jupyter** (Microsoft)
2. Open the project folder in VS Code. Use **File > Open Folder**.
3. Open the command palette with `Ctrl+Shift+P` on Windows and Linux, or `Cmd+Shift+P` on macOS.
4. Run **Python: Select Interpreter**.
5. Select the interpreter in `.venv`. The path ends with `.venv/bin/python` on Linux, or `.venv\Scripts\python.exe` on Windows.
6. Open a notebook file, for example `scripts/.../your_notebook.ipynb`.
7. Select the kernel in the upper right corner:
   1. Select **Select Kernel**.
   2. Select **Python Environments**.
   3. Select the `.venv` entry. Or select **Python (care-sound-monitor)** from **Jupyter Kernels**.
8. Run a cell. Check that the first line of the notebook imports the project packages without error.

CAUTION: If VS Code does not find `.venv`, close VS Code. Delete the `.venv` folder only if you must recreate it, then run `poetry install` again.

---

## 6. Update and Add Dependencies

The file `pyproject.toml` lists the dependencies that you want. The file `poetry.lock` lists the exact versions that Poetry installs. Both files must stay in the project. Do not edit `poetry.lock` by hand.

### 6.1 Add a runtime dependency

```bash
poetry add pandas
poetry add "scikit-learn>=1.5"
```

### 6.2 Add a development dependency

Use the `dev` group for tools that are not necessary to run the project:

```bash
poetry add --group dev black
```

### 6.3 Remove a dependency

```bash
poetry remove matplotlib
poetry remove --group dev black
```

### 6.4 Update one dependency

```bash
poetry update pandas
```

### 6.5 Update all dependencies

```bash
poetry update
```

WARNING: This command can change many versions. Run `pytest -q` and the notebooks after you update all dependencies.

### 6.6 Check dependencies

Show the dependency tree:

```bash
poetry show --tree
```

Show the packages with a newer version:

```bash
poetry show --outdated
```

Check the project files:

```bash
poetry check
poetry check --lock
```

The command `poetry check --lock` shows an error if `pyproject.toml` and `poetry.lock` do not match.

### 6.7 Edit `pyproject.toml` by hand

1. Edit the dependency list in `pyproject.toml`.
2. Update the lock file:

   ```bash
   poetry lock
   ```

3. Install the new state:

   ```bash
   poetry install
   ```

### 6.8 Synchronize after a pull

When another team member changes the dependencies, the lock file can change. Run this command to match your environment to the lock file:

```bash
poetry install --sync
```

The option `--sync` removes the packages that are not in `poetry.lock`.

---

## 7. Maintenance Commands

| Task                           | Command                                          |
| ------------------------------ | ------------------------------------------------ |
| Show environment path          | `poetry env info`                                |
| List environments              | `poetry env list`                                |
| Delete the current environment | `poetry env remove python`                       |
| Recreate the environment       | `poetry env remove python` then `poetry install` |
| Run tests                      | `poetry run pytest -q`                           |
| Run the linter                 | `poetry run ruff check .`                        |
| Show installed packages        | `poetry show`                                    |

WARNING: `poetry env remove` deletes the environment folder. It does not delete project files or data.

---

## 8. Troubleshooting

| Problem                              | Solution                                                                                             |
| ------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| `poetry: command not found`          | Check the `PATH` variable (section 2). Open a new terminal.                                          |
| Poetry uses the wrong Python version | Run `poetry env use python3.11` and then `poetry install`.                                           |
| Notebook does not find packages      | Select the `.venv` kernel (section 5). Check with `poetry env info`.                                 |
| `poetry check --lock` fails          | Run `poetry lock` to update `poetry.lock`.                                                           |
| Package install fails on Windows     | Install the Microsoft C++ Build Tools, then run `poetry install` again.                              |
| Kernel does not appear in VS Code    | Run `poetry run python -m ipykernel install --user --name care-sound-monitor` again. Reload VS Code. |
