import importlib.util
import sys
import types
from importlib.machinery import ModuleSpec
from pathlib import Path


def configure_test_environment() -> None:
    project_root = Path(__file__).resolve().parents[1]
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    _install_mysql_stub_if_missing()


def _install_mysql_stub_if_missing() -> None:
    if "mysql.connector" in sys.modules:
        return
    if _has_importable_module("mysql"):
        return

    mysql_module = types.ModuleType("mysql")
    connector_module = types.ModuleType("mysql.connector")
    connection_module = types.ModuleType("mysql.connector.connection")
    mysql_module.__spec__ = ModuleSpec("mysql", loader=None)
    connector_module.__spec__ = ModuleSpec("mysql.connector", loader=None)
    connection_module.__spec__ = ModuleSpec("mysql.connector.connection", loader=None)

    class MySQLConnection:
        pass

    class Error(Exception):
        pass

    connector_module.Error = Error
    connector_module.connect = _missing_mysql_connect
    connection_module.MySQLConnection = MySQLConnection
    connector_module.connection = connection_module
    mysql_module.connector = connector_module

    sys.modules["mysql"] = mysql_module
    sys.modules["mysql.connector"] = connector_module
    sys.modules["mysql.connector.connection"] = connection_module


def _missing_mysql_connect(*_args, **_kwargs):
    raise RuntimeError("mysql-connector-python is not installed in this test environment")


def _has_importable_module(module_name: str) -> bool:
    try:
        return importlib.util.find_spec(module_name) is not None
    except ValueError:
        return False
