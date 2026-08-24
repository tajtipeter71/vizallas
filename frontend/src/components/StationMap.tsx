import { useEffect, useRef } from "react";
import {
  CircleMarker,
  MapContainer,
  Popup,
  TileLayer,
  Tooltip,
  useMap,
} from "react-leaflet";
import type { Station } from "../types";
import { levelColor } from "../util";

interface Props {
  stations: Station[];
  selected: string | null;
  onSelect: (code: string) => void;
}

/** A térképet a kiválasztott állomásra mozgatja (középre állít). */
function MapController({ station }: { station: Station | null }) {
  const map = useMap();
  const first = useRef(true);
  useEffect(() => {
    if (!station || !Number.isFinite(station.lat as number) || !Number.isFinite(station.lon as number)) {
      return;
    }
    const lat = station.lat as number;
    const lon = station.lon as number;
    // Következő frame-ben, hogy a térkép biztosan ki legyen mérve (0 méret NaN-t okoz).
    const id = requestAnimationFrame(() => {
      try {
        const size = map.getSize();
        const current = map.getZoom();
        const zoom = Math.max(Number.isFinite(current) ? current : 6, 9);
        if (first.current || !size || size.x === 0 || size.y === 0) {
          // Első pozicionálás vagy még nincs méret -> azonnali, animáció nélkül.
          first.current = false;
          map.setView([lat, lon], zoom, { animate: false });
        } else {
          map.flyTo([lat, lon], zoom, { duration: 0.6 });
        }
      } catch {
        /* pozicionálási hiba – nem kritikus, a térkép ettől még használható */
      }
    });
    return () => cancelAnimationFrame(id);
  }, [station, map]);
  return null;
}

export default function StationMap({ stations, selected, onSelect }: Props) {
  const withCoords = stations.filter(
    (s) => Number.isFinite(s.lat as number) && Number.isFinite(s.lon as number),
  );
  const selectedStation = stations.find((s) => s.code === selected) ?? null;

  return (
    <MapContainer center={[47.2, 19.4]} zoom={6} scrollWheelZoom className="map">
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <MapController station={selectedStation} />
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
            {/* A kiválasztott címkéje állandóan látszik, a többié hoverre. */}
            <Tooltip key={isSel ? "perm" : "hover"} permanent={isSel} direction="top">
              {st.name}
              {isSel && st.latest_cm !== null ? ` · ${st.latest_cm} cm` : ""}
            </Tooltip>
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
