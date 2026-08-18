import { CircleMarker, MapContainer, Popup, TileLayer, Tooltip } from "react-leaflet";
import type { Station } from "../types";
import { levelColor } from "../util";

interface Props {
  stations: Station[];
  selected: string | null;
  onSelect: (code: string) => void;
}

export default function StationMap({ stations, selected, onSelect }: Props) {
  const withCoords = stations.filter((s) => s.lat !== null && s.lon !== null);

  return (
    <MapContainer
      center={[47.2, 19.4]}
      zoom={6}
      scrollWheelZoom
      className="map"
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {withCoords.map((st) => {
        const isSel = st.code === selected;
        return (
          <CircleMarker
            key={st.code}
            center={[st.lat as number, st.lon as number]}
            radius={isSel ? 9 : 6}
            pathOptions={{
              color: isSel ? "#dc2626" : "#1e3a8a",
              weight: isSel ? 3 : 1,
              fillColor: levelColor(st.latest_cm),
              fillOpacity: 0.85,
            }}
            eventHandlers={{ click: () => onSelect(st.code) }}
          >
            <Tooltip>{st.name}</Tooltip>
            <Popup>
              <strong>{st.name}</strong> ({st.river})
              <br />
              {st.latest_cm === null
                ? "nincs adat"
                : `${st.latest_cm} cm (${st.latest_date})`}
            </Popup>
          </CircleMarker>
        );
      })}
    </MapContainer>
  );
}
