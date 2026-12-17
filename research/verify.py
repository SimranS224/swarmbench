"""Independent encoding of the one-guest problem. Read graph6 on stdin."""
import sys
import networkx as nx
import pycosat

def groups(g,k):
    for clique in nx.enumerate_all_cliques(g):
        if len(clique)>k: break
        if len(clique)==k: yield clique

for row,line in enumerate(sys.stdin.buffer,1):
    g=nx.from_graph6_bytes(line.strip())
    h=nx.complement(g)
    if len(g)!=42 or next(groups(g,5),None) or next(groups(h,5),None):
        raise ValueError(row)
    # Variable i+1 means guest 43 knows person i.
    clauses=[[-i-1 for i in c] for c in groups(g,4)]
    clauses.extend([[i+1 for i in c] for c in groups(h,4)])
    answer=pycosat.solve(clauses)
    print(row,len(clauses),answer,sep=',',flush=True)
