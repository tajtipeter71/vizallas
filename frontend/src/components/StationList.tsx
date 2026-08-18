import type { Station } from "../types";
import { levelColor } from "../util";

interface Props {
  stations: Station[];
  selected: string | null;
  onSelect: (code: string) => void;
}

export default function StationList({ stations, selected, onSelect }: Props) {
  // Folyó szerint csoportosítás, a sort_order (API sorrend) megőrzésével.
  const groups: { river: string; items: Station[] }[] = [];
  for (const st of stations) {
    let g = groups.find((x) => x.river === st.river);
    if (!g) {
      g = { river: st.river, items: [] };
      groups.push(g);
    }
    g.items.push(st);
  }

  return (
    <div className="station-list">
      {groups.map((g) => (
        <div key={g.river} className="river-group">
          <h3 className="river-title">{g.river}</h3>
          {g.items.map((st) => (
            <button
              key={st.code}
              className={`station-item${selected === st.code ? " active" : ""}`}
              onClick={() => onSelect(st.code)}
            >
              <span className="station-name">
                {st.name}
                {st.country !== "HU" && <span className="flag"> {st.country}</span>}
              </span>
              <span className="station-value" style={{ color: levelColor(st.latest_cm) }}>
                {st.latest_cm === null ? "–" : `${st.latest_cm} cm`}
              </span>
            </button>
          ))}
        </div>
      ))}
    </div>
  );
}
