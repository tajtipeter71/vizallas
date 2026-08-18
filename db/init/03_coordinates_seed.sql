-- Állomás-koordináták (OpenStreetMap Nominatim, településközpont).
-- Generálva: ingest/tools/geocode_stations.py
-- Idempotens: a stations táblát frissíti kód alapján.

UPDATE stations SET lat=48.883035, lon=12.742346 WHERE code='342004';  -- Duna, Pfelling
UPDATE stations SET lat=48.677994, lon=13.118189 WHERE code='342002';  -- Duna, Hofkirchen
UPDATE stations SET lat=48.574823, lon=13.460974 WHERE code='342003';  -- Duna, Passau
UPDATE stations SET lat=48.377916, lon=15.469518 WHERE code='242011';  -- Duna, Kienstock
UPDATE stations SET lat=48.345184, lon=16.321540 WHERE code='242013';  -- Duna, Korneuburg
UPDATE stations SET lat=48.174586, lon=16.982610 WHERE code='142301';  -- Duna, Dévény
UPDATE stations SET lat=48.151699, lon=17.109306 WHERE code='142302';  -- Duna, Pozsony
UPDATE stations SET lat=47.800010, lon=17.660760 WHERE code='142306';  -- Duna, Medve
UPDATE stations SET lat=47.764457, lon=17.686893 WHERE code='442502';  -- Duna, Nagybajcs
UPDATE stations SET lat=47.733143, lon=17.827923 WHERE code='442521';  -- Duna, Gönyű
UPDATE stations SET lat=47.741735, lon=18.121826 WHERE code='442522';  -- Duna, Komárom
UPDATE stations SET lat=47.785694, lon=18.740338 WHERE code='442025';  -- Duna, Esztergom
UPDATE stations SET lat=47.789114, lon=18.958726 WHERE code='442527';  -- Duna, Nagymaros
UPDATE stations SET lat=47.497879, lon=19.040238 WHERE code='442027';  -- Duna, Budapest
UPDATE stations SET lat=46.964905, lon=18.940505 WHERE code='442028';  -- Duna, Dunaújváros
UPDATE stations SET lat=46.810432, lon=18.922292 WHERE code='442029';  -- Duna, Dunaföldvár
UPDATE stations SET lat=46.622947, lon=18.858936 WHERE code='442030';  -- Duna, Paks
UPDATE stations SET lat=46.178547, lon=18.951725 WHERE code='442031';  -- Duna, Baja
UPDATE stations SET lat=45.993384, lon=18.682108 WHERE code='442032';  -- Duna, Mohács
UPDATE stations SET lat=48.097994, lon=22.818379 WHERE code='444226';  -- Tisza, Tiszabecs
UPDATE stations SET lat=48.065310, lon=22.512494 WHERE code='444503';  -- Tisza, Tivadar
UPDATE stations SET lat=48.126764, lon=22.312647 WHERE code='444227';  -- Tisza, Vásárosnamény
UPDATE stations SET lat=48.402906, lon=22.178768 WHERE code='444510';  -- Tisza, Záhony
UPDATE stations SET lat=48.123553, lon=21.411389 WHERE code='444228';  -- Tisza, Tokaj
UPDATE stations SET lat=47.499457, lon=20.492504 WHERE code='444536';  -- Tisza, Kisköre felső
UPDATE stations SET lat=47.499457, lon=20.492504 WHERE code='444537';  -- Tisza, Kisköre alsó
UPDATE stations SET lat=47.175383, lon=20.194628 WHERE code='444229';  -- Tisza, Szolnok
UPDATE stations SET lat=46.709762, lon=20.153731 WHERE code='444230';  -- Tisza, Csongrád
UPDATE stations SET lat=46.524022, lon=20.186003 WHERE code='444574';  -- Tisza, Mindszent
UPDATE stations SET lat=46.254631, lon=20.148602 WHERE code='444231';  -- Tisza, Szeged
UPDATE stations SET lat=45.595567, lon=20.133449 WHERE code='544030';  -- Tisza, Újbecse
UPDATE stations SET lat=47.206068, lon=18.624735 WHERE code='442558';  -- Velencei tó, Agárd
UPDATE stations SET lat=46.883931, lon=17.847680 WHERE code='442600';  -- Balaton átlag (tó középpont)
UPDATE stations SET lat=47.716150, lon=16.652778 WHERE code='442613';  -- Fertő tó, Fertőrákos
