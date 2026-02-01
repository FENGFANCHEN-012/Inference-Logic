# resolution_engine.py
from __future__ import annotations
from typing import FrozenSet, Set, Tuple

Literal = str
Clause = FrozenSet[Literal]
CNF = Set[Clause]

def neg(lit: Literal) -> Literal:
    return lit[1:] if lit.startswith("~") else "~" + lit


def is_tautology(c: Clause) -> bool:  # if appear p or not p it will be true 
    return any(neg(l) in c for l in c)


def resolve(c1: Clause, c2: Clause) -> Set[Clause]:
    out: Set[Clause] = set()
    for l in c1:
        if neg(l) in c2:  # if c1 v c2 and not c1 v c3 then c1 v c3
            r = frozenset((c1 - {l}) | (c2 - {neg(l)}))
            if not is_tautology(r):
                out.add(r)
    return out



def entails(kb: CNF, query: Literal, max_steps: int = 50_000) -> bool:
    """
    KB ⊨ query  iff  (KB ∧ ¬query) leads to empty clause via resolution.
    """
    clauses: Set[Clause] = set(kb)
    clauses.add(frozenset({neg(query)}))  # add ¬query to determine whether entail 
    new: Set[Clause] = set()
    steps = 0
    while True:
        base = list(clauses)
        n = len(base)

        for i in range(n):
            for j in range(i + 1, n):
                steps += 1
                if steps > max_steps:
                    return False

                for r in resolve(base[i], base[j]): 
                    if len(r) == 0:   # empty clause
                        return True
                    new.add(r)

        if new.issubset(clauses):
            return False

        clauses |= new
        new = set()
