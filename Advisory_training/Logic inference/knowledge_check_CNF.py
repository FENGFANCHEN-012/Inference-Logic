

from __future__ import annotations
from typing import Dict, FrozenSet, List, Set, Tuple

from inference_resolution import entails, neg # neg is used for convenience
from rule import rules_cnf  # 


Literal = str
Clause = FrozenSet[Literal]
CNF = Set[Clause]



# handle complicated sentence

def expand_facts(expr: str) -> List[Literal]:
    s = expr.replace("(", " ").replace(")", " ")
    # Split by AND
    parts = [p.strip() for p in s.split("AND") if p.strip()]
    facts: List[Literal] = []
    seen = set()

    for p in parts:
        # Normalize multiple spaces
        lit = " ".join(p.split())

        # Handle double negation
        while lit.startswith("~~"):
            lit = lit[2:].strip()

        # 
        if lit and lit not in seen:
            facts.append(lit)
            seen.add(lit)

    return facts





def unit(lit: Literal) -> Clause:
    """Unit clause for a single literal."""
    return frozenset({lit})


def make_kb(rules: CNF, facts: List[Literal]) -> CNF:
   # kb = fact + rule
    kb: CNF = set(rules)
    for f in facts:
        kb.add(unit(f))
    return kb


def infer(kb: CNF, query: Literal) -> bool:

    return entails(kb, query)  # find out whether get empty set


def find_violated_rules(
    rules: CNF,
    rule_table: List[Tuple[str, str, Clause]],
    facts: List[Literal],
    query: Literal
) -> List[str]:
    """
    Identify violation rules for an entailment using rule ablation:
    If KB entails query, but (KB - {Ri}) no longer entails query,
    then Ri is marked as a violated/critical rule for this scenario.
    """
    
    full_kb = make_kb(rules, facts)
    if not infer(full_kb, query):
        return []

    violated: List[str] = []
    for rid, _english, r_clause in rule_table:
        
        reduced_rules = set(rules)
        if r_clause in reduced_rules:
            reduced_rules.remove(r_clause)  #gradually remove 

        reduced_kb = make_kb(reduced_rules, facts)  # combine fact with rule become knowledge
        if not infer(reduced_kb, query):  # if remove but can't reduce entailment 
            violated.append(rid) # find the violation
    return violated


def route_invalid_reasons(kb: CNF, used_segments: List[Literal]) -> List[Literal]:
    """
    Route invalid if:
      (A) KB ⊨ BAD_ROUTE
      OR
      (B) KB ⊨ ¬U_x for any segment U_x that the route uses
          (TODAY -> ¬U_SB_T5)
    Returns list of query that were entailed and make route invalid.
    """
    reasons: List[Literal] = []
    if infer(kb, "BAD_ROUTE"):  # check if it is bad route
        reasons.append("BAD_ROUTE")

    for u in used_segments:  # A -> B  become not A or B 
        # if KB entails negation of a used segment, route violates an operational rule
        if infer(kb, neg(u)):  # e.g. entails "~U_SB_T5"
            reasons.append(neg(u))
    return reasons


def classify_scenario(kb: CNF, used_segments: List[Literal]) -> str:
    
    
    """
   
      - "Contradictory" if INC_ADV entailed
      - "Invalid" if route invalid (BAD_ROUTE or forbidden used-segment)
      - "Valid" otherwise
    """
    
    
    if infer(kb, "INC_ADV"):
        return "Contradictory"   # 

    if route_invalid_reasons(kb, used_segments):
        return "Invalid"  #

    return "Valid"  #


def print_scenario(
    name: str,
    mode: str,
    facts: List[Literal],
    used_segments: List[Literal],
    rules: CNF,
    rule_table: List[Tuple[str, str, Clause]],
) -> None:
    
    kb = make_kb(rules, facts)

    bad = infer(kb, "BAD_ROUTE")
    inc = infer(kb, "INC_ADV")
    contra = infer(kb, "CONTRA")

    label = classify_scenario(kb, used_segments)
    reasons = route_invalid_reasons(kb, used_segments)

    print("=" * 60)
    print(f"{name}  |  Mode: {mode}  |  Type: {label}")
    print(f"Facts: {facts}")
    print(f"Used segments: {used_segments}")
    print(f"Inference: BAD_ROUTE={bad}, CONTRA={contra}, INC_ADV={inc}")

    # set up violated rule set
    
    violated_rules: List[str] = []

    # 1) If route invalid because BAD_ROUTE, explain BAD_ROUTE
    if "BAD_ROUTE" in reasons:
        violated_rules += find_violated_rules(rules, rule_table, facts, "BAD_ROUTE")

    # 2) If route invalid because KB entails ~U_x, explain ~U_x (mode violation etc.)
    for r in reasons:
        if r.startswith("~U_"):
            violated_rules += find_violated_rules(rules, rule_table, facts, r)

    # 3) If advisory inconsistent, explain INC_ADV
    if inc:
        violated_rules += find_violated_rules(rules, rule_table, facts, "INC_ADV")

    violated_rules = sorted(set(violated_rules))

    if label != "Valid":
        print(f"Invalid/Contradictory reasons (entailed): {reasons if reasons else ['INC_ADV']}")
        print(f"Violated / critical rule IDs: {violated_rules if violated_rules else ['(none found)']}")
    else:
        print("Violated / critical rule IDs: (none)")

    print()


def main():
    # Load CNF rules + table (rule IDs + english + clause)
    rules, rule_table = rules_cnf()


    # Scenarios 

    scenarios: List[Dict] = [
    dict(
        name="S1 Today normal",
        mode="TODAY",
        fact_expr="TODAY AND (U_TM_EX AND U_EX_CA)",
        used=["U_TM_EX", "U_EX_CA"],
    ),
    
    
    dict(
        name="S2 Today + C_TM_EX while using TM-EX",
        mode="TODAY",
        
        fact_expr="(TODAY AND C_TM_EX) AND (U_TM_EX AND U_EX_CA)",
        
        used=["U_TM_EX", "U_EX_CA"],
    ),

    dict(
        name="S3 Future normal (uses SB-T5 and T5-TM)",
        mode="FUTURE",
        fact_expr="FUTURE AND (U_SB_T5 AND U_T5_TM) AND U_TM_EX",
        used=["U_SB_T5", "U_T5_TM", "U_TM_EX"],
    ),
    
    dict(
        name="S4 Future + C_TM_EX while using TM-EX",
        mode="FUTURE",
        fact_expr="FUTURE AND (C_TM_EX AND U_TM_EX)",
        used=["U_TM_EX"],
    ),
    dict(
        name="S5 Future advisory contradiction at T5",
        mode="FUTURE",
        # double negation 
        fact_expr="FUTURE AND ~~C_T5 AND OP_T5",
        used=[],
    ),
    
    
    #################3
    dict(
        name="S6 Today advisory contradiction at T5",
        mode="TODAY",
        fact_expr="TODAY AND OP_T5",
        used=[],
    ),
    dict( 
       name="S7 Advisory contradiction on EX–CA (INC_ADV)",
        mode="TODAY",
        fact_expr="TODAY AND (C_EX_CA AND OP_EX_CA)",
        used=[],
    ),
    dict( ##################
        name="s8 TODAY Chinatown advisory contradiction (CT_DG)",
        mode="TODAY",
        fact_expr="TODAY AND (~~OP_CT_DG AND ~~C_CT_DG)",
        used=[],
    ),
    
    dict(
        name="s9 Today ChinaTown close, route use CT_HF will be invalid",
        mode="TODAY",
        fact_expr="TODAY AND (C_CT AND U_CT_HF)",
        used=[],
    ),
   
    dict(
        name="S10 Advisory contradiction on SB–T5 (via T5 closure)",
        mode="FUTURE",
        fact_expr="FUTURE AND C_T5 AND OP_SB_T5",
        used=[],
    ),
    
 
    dict(
        name="S11 FUTURE derived contradiction on T5–TM (via C_T5)",
        mode="FUTURE",
        fact_expr="FUTURE AND (C_T5 AND ~~OP_T5_TM)",
        used=[],
    )]
  

    
    
    for s in scenarios:
        facts = expand_facts(s["fact_expr"])
        print_scenario(
            name=s["name"],
            mode=s["mode"],
            facts=facts,
            used_segments=s["used"],
            rules=rules,
            rule_table=rule_table,
        )


if __name__ == "__main__":
    main()