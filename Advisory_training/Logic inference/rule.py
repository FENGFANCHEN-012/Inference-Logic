
from __future__ import annotations
from typing import FrozenSet, List, Set, Tuple

Literal = str
Clause = FrozenSet[Literal]
CNF = Set[Clause]


def negative(lit: Literal) -> Literal:
    """Negate a literal string."""
    return lit[1:] if lit.startswith("~") else "~" + lit


def clause(*lits: Literal) -> Clause:
    """Create a CNF clause (disjunction) from literals."""
    return frozenset(lits)


def rules_cnf() -> Tuple[CNF, List[Tuple[str, str, Clause]]]:
 
 
    rule_table: List[Tuple[str, str, Clause]] = []


    # 1) MODE & ROUTE / OPERATIONS RULES (Core routing constraints)
    
    
    # ----------------------------
    # MODE RULES (Today vs Future)
    # ----------------------------

    # R1: today cannot use all future only route

    
    rule_table.append((
        "R1",
        "If TODAY mode, Open T5 is contradiction",
        clause("~TODAY", "~OP_T5", "CONTRA")
    ))
    




    # R2: today cannot use hougang to t5 
    rule_table.append((
        "R2",
        "If TODAY mode, the future CRL-to-T5 connection HG–T5 must not be used.",
        clause("~TODAY", "~U_HG_T5")
    ))


    # R3: if use  china town to doby ghaut,  route however it is closed then bad route 
    rule_table.append((
        "R3",
        "If the route uses CT-DG while CT-DG is closed, the route is invalid.",
         clause("~U_CT_DG", "~C_CT_DG", "BAD_ROUTE")
    ))


    # R4: 
    rule_table.append((
        "R4",
        "If TODAY mode and the route uses T5–TM (future-only), the route is invalid.",
        clause("~TODAY", "~U_T5_TM", "BAD_ROUTE")
    ))


    # SERVICE ADJUSTMENT  OPERATIONS (works/closures)


    # R5: 
    rule_table.append((
        "R5",
        "If the route uses TM–EX while TM–EX is closed (integration works), the route is invalid.",
        clause("~U_TM_EX", "~C_TM_EX", "BAD_ROUTE")
    ))

    # R6: 
    rule_table.append((
        "R6",
        "If the route uses EX–CA while EX–CA is closed or suspended, the route is invalid.",
        clause("~U_EX_CA", "~C_EX_CA", "BAD_ROUTE")
    ))

    # R7: 
    rule_table.append((
        "R7",
        "If T5 station is closed, then SB–T5 is treated as closed (no access to interchange).",
        clause("~C_T5", "C_SB_T5")
    ))

    # R8: 
    rule_table.append((
        "R8",
        "If T5 station is closed, then T5–TM is treated as closed (no interchange access).",
        clause("~C_T5", "C_T5_TM")
    ))

    # R9: 
    rule_table.append((
        "R9",
        "If T5 station is closed, then HG–T5 is treated as closed (no interchange access).",
        clause("~C_T5", "C_HG_T5")
    ))

    # R10: Use china town to harbourfront but if it is closed, route is invalid 
    rule_table.append((
    "R10",
    "If Chinatown (CT) station is closed and the route uses CT–HF, the route is invalid.",
    clause("~C_CT", "~U_CT_HF", "BAD_ROUTE")
))

 
######################3

 # 2) ADVISORY CONSISTENCY RULES (Internal self-consistency)
    # R11: 
    rule_table.append((
        "R11",
        "If advisories claim TM–EX is operational while it is closed, that is a contradiction.",
        clause("~OP_TM_EX", "~C_TM_EX", "CONTRA")
    ))

    # R12: 
    rule_table.append((
        "R12",
        "If advisories claim T5 station is operational while it is closed, that is a contradiction.",
        clause("~OP_T5", "~C_T5", "CONTRA")
    ))

    # R13: 
    rule_table.append((
        "R13",
        "If a contradiction is deduced, the advisory set is internally inconsistent.",
        clause("~CONTRA", "INC_ADV")
    ))


    # EXTRA 


    # R14: if use sb to t5 close route invalid
    rule_table.append((
        "R14",
        "If the route uses SB–T5 while T5 station is closed, the route is invalid (cannot enter the interchange).",
        clause("~U_SB_T5", "~C_T5", "BAD_ROUTE")
    ))

    # R15: if advisory say China town to doby ghaut is operational but it is closed then contra
    rule_table.append((
        "R15",
        "If advisories claim CT_DG is operational while CH_DG is closed, that is a contradiction.",
        clause("~OP_CT_DG", "~C_CT_DG", "CONTRA")
    ))

    # R16: if use tm to ex but ex ca closed then bad route
    rule_table.append((
        "R16",
        "If the route uses TM–EX while the airport branch EX–CA is closed (service adjustments), the route is invalid (airport corridor disrupted).",
        clause("~U_TM_EX", "~C_EX_CA", "BAD_ROUTE")
    ))

    # R17: if advisory say tm - ex is operation, but ex ca is close then contra
    rule_table.append((
        "R17",
        "If advisories claim TM–EX is operational while EX–CA is closed (airport corridor disruption), that is a contradiction.",
        clause("~C_EX_CA", "~OP_TM_EX", "CONTRA")
    ))


    # 4) MORE ADVISORY CONTRADICTIONS 


    # R18: 
    rule_table.append((
        "R18",
        "If advisories claim EX–CA is operational while EX–CA is closed, that is a contradiction.",
        clause("~OP_EX_CA", "~C_EX_CA", "CONTRA")
    ))

    # R19: 
    rule_table.append((
        "R19",
        "If advisories claim SB–T5 is operational while SB–T5 is closed (e.g., due to T5 closure), that is a contradiction.",
        clause("~OP_SB_T5", "~C_SB_T5", "CONTRA")
    ))

    # R20: 
    rule_table.append((
        "R20",
        "If advisories claim T5–TM is operational while T5–TM is closed (e.g., due to T5 closure), that is a contradiction.",
        clause("~OP_T5_TM", "~C_T5_TM", "CONTRA")
    ))

    # R21: 
    rule_table.append((
        "R21",
        "If advisories claim HG–T5 is operational while HG–T5 is closed (e.g., due to T5 closure), that is a contradiction.",
        clause("~OP_HG_T5", "~C_HG_T5", "CONTRA")
    ))
    
    # suspend all future only route in today mode
    rule_table.append((
        "R22",
        "If TODAY mode, Not using T5",
        clause("~TODAY", "~U_T5")
    ))
    
    rule_table.append((
        "R23",
        "If TODAY mode, Not using SB_T5",
        clause("~TODAY", "~U_SB_T5")
    ))
    


    cnf_rules: CNF = {c for (_rid, _en, c) in rule_table}
    # return as CNF 
    return cnf_rules, rule_table


def print_rules() -> None:
    _cnf, table = rules_cnf()
    for rid, en, c in table:
        print(f"{rid}: {en}")
        print(f"     CNF: {sorted(c)}\n")


if __name__ == "__main__":
   print_rules()
