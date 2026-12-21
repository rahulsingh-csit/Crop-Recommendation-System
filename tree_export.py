def tree_nodes(tree):
    t = tree.tree_
    nodes = []
    for i in range(t.node_count):
        if t.children_left[i] == -1:
            votes = t.value[i, 0]
            nodes.append([[j,float(v/votes.sum())] for j,v in enumerate(votes) if v])
        else:
            nodes.append([int(t.feature[i]), float(t.threshold[i]),
                          int(t.children_left[i]), int(t.children_right[i])])
    return nodes

