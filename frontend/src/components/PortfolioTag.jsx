const TECH_COLORS = {
  python: "#3776AB",
  javascript: "#F0DB4F",
  react: "#61DAFB",
  node: "#68A063",
  java: "#E76F00",
  sql: "#F29111",
  tensorflow: "#FF6F00",
  pytorch: "#EE4C2C",
  django: "#092E20",
  flask: "#000000",
  docker: "#2496ED",
  html: "#E34C26",
};

function getTechColor(techstack) {
  const lower = techstack.toLowerCase();
  for (const [keyword, color] of Object.entries(TECH_COLORS)) {
    if (lower.includes(keyword)) return color;
  }
  return "#6C5CE7";
}

export default function PortfolioTag({ project, onDelete }) {
  const color = getTechColor(project.techstack);

  return (
    <div className="flex items-center justify-between bg-white border border-gray-100 rounded-lg px-3 py-2.5 mb-2 shadow-sm hover:shadow-md transition-shadow">
      <div className="flex items-center gap-2 min-w-0">
        <span
          className="w-2 h-2 rounded-full flex-shrink-0"
          style={{ backgroundColor: color }}
        />
        <span className="text-sm font-medium text-gray-800 truncate">
          {project.techstack}
        </span>
      </div>
      <button
        onClick={() => onDelete(project.id)}
        className="text-gray-400 hover:text-red-500 text-sm ml-2 flex-shrink-0"
      >
        ✕
      </button>
    </div>
  );
}