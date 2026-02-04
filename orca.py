from __future__ import annotations
import inspect
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional

import pandas as pd

_TABLES: Dict[str, pd.DataFrame] = {}
_STEPS: Dict[str, Callable[..., Any]] = {}
_INJECTABLES: Dict[str, Any] = {}

def add_table(name: str, df: pd.DataFrame) -> None:
    _TABLES[name] = df.copy()

def get_table(name: str) -> pd.DataFrame:
    return _TABLES[name]

def add_injectable(name: str, value: Any) -> None:
    _INJECTABLES[name] = value

def get_injectable(name: str) -> Any:
    return _INJECTABLES[name]

@dataclass
class TableWrapper:
    name: str
    df: pd.DataFrame
    def to_frame(self) -> pd.DataFrame:
        return self.df.copy()

def _resolve_arg(arg_name: str) -> Any:
    if arg_name in _TABLES:
        return TableWrapper(arg_name, _TABLES[arg_name])
    if arg_name in _INJECTABLES:
        return _INJECTABLES[arg_name]
    raise KeyError(f"Не найден аргумент '{arg_name}'. Доступные таблицы: {list(_TABLES)}; injectables: {list(_INJECTABLES)}")

def step(name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        _STEPS[name] = fn
        return fn
    return decorator

def run(step_names: List[str], iter_vars: Optional[Iterable[Any]] = None) -> None:
    if iter_vars is None:
        iter_vars = [None]
    for it in iter_vars:
        if it is not None:
            add_injectable("iter_var", it)
            add_injectable("year", it)

        for s in step_names:
            if s not in _STEPS:
                raise KeyError(f"Шаг '{s}' не зарегистрирован. Доступные шаги: {list(_STEPS)}")
            fn = _STEPS[s]
            sig = inspect.signature(fn)
            kwargs = {p.name: _resolve_arg(p.name) for p in sig.parameters.values()}
            fn(**kwargs)
