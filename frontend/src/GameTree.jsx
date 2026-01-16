import React from "react";

export default function GameTree({ tree }) {
  let rootId;
  let nodesMap;

  // cazul 1: { root_id, tree }
  if (tree?.root_id !== undefined && tree?.tree) {
    rootId = tree.root_id;
    nodesMap = tree.tree;
  }
  // cazul 2: doar mapa de noduri → root = 0
  else if (typeof tree === "object" && tree["0"]) {
    rootId = 0;
    nodesMap = tree;
  }
  else {
    console.error("INVALID TREE STRUCTURE:", tree);
    return (
      <div className="text-red-600 font-semibold">
        Game tree data is invalid.
      </div>
    );
  }

  const nodes = [];
  const edges = [];

  const dfs = (nodeId, x, y, width) => {
    const node = nodesMap[String(nodeId)];
    if (!node) return;

    nodes.push({ id: nodeId, x, y, value: node.value });

    if (!node.children?.length) return;

    const gap = width / node.children.length;

    node.children.forEach((childId, i) => {
      const cx = x - width / 2 + gap / 2 + i * gap;
      const cy = y + 100;

      edges.push({ from: nodeId, to: childId });
      dfs(childId, cx, cy, width / 2);
    });
  };

  dfs(rootId, 400, 40, 400);

  return (
    <svg width="800" height="420">
      {edges.map((e, i) => {
        const a = nodes.find(n => n.id === e.from);
        const b = nodes.find(n => n.id === e.to);
        if (!a || !b) return null;

        return (
          <line
            key={i}
            x1={a.x}
            y1={a.y}
            x2={b.x}
            y2={b.y}
            stroke="#555"
          />
        );
      })}

      {nodes.map((n, i) => (
        <g key={i}>
          <circle
            cx={n.x}
            cy={n.y}
            r="18"
            fill={n.value !== null ? "#fecaca" : "#dbeafe"}
            stroke="#333"
          />
          <text
            x={n.x}
            y={n.y + 5}
            textAnchor="middle"
            fontSize="12"
            fontWeight="bold"
          >
            {n.value !== null ? n.value : `N${n.id}`}
          </text>
        </g>
      ))}
    </svg>
  );
}
