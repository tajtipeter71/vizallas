-- Mérőállomások törzsadata (a hydroinfo.hu select-listája alapján).
-- sort_order: folyásirány szerinti sorrend (fentről lefelé), a lista sorrendjét követi.
-- Idempotens: ON CONFLICT a kód alapján frissít, így kézzel is újrafuttatható.

INSERT INTO stations (code, file_name, river, name, country, is_lake, sort_order) VALUES
    -- Duna (felső szakasz, határon túli állomások)
    ('342004', 'tb342004.htm', 'Duna',  'Pfelling',      'DE', FALSE,  1),
    ('342002', 'tb342002.htm', 'Duna',  'Hofkirchen',    'DE', FALSE,  2),
    ('342003', 'tb342003.htm', 'Duna',  'Passau',        'DE', FALSE,  3),
    ('242011', 'tb242011.htm', 'Duna',  'Kienstock',     'AT', FALSE,  4),
    ('242013', 'tb242013.htm', 'Duna',  'Korneuburg',    'AT', FALSE,  5),
    ('142301', 'tb142301.htm', 'Duna',  'Dévény',        'SK', FALSE,  6),
    ('142302', 'tb142302.htm', 'Duna',  'Pozsony',       'SK', FALSE,  7),
    ('142306', 'tb142306.htm', 'Duna',  'Medve',         'SK', FALSE,  8),
    -- Duna (magyarországi szakasz)
    ('442502', 'tb442502.htm', 'Duna',  'Nagybajcs',     'HU', FALSE,  9),
    ('442521', 'tb442521.htm', 'Duna',  'Gönyű',         'HU', FALSE, 10),
    ('442522', 'tb442522.htm', 'Duna',  'Komárom',       'HU', FALSE, 11),
    ('442025', 'tb442025.htm', 'Duna',  'Esztergom',     'HU', FALSE, 12),
    ('442527', 'tb442527.htm', 'Duna',  'Nagymaros',     'HU', FALSE, 13),
    ('442027', 'tb442027.htm', 'Duna',  'Budapest',      'HU', FALSE, 14),
    ('442028', 'tb442028.htm', 'Duna',  'Dunaújváros',   'HU', FALSE, 15),
    ('442029', 'tb442029.htm', 'Duna',  'Dunaföldvár',   'HU', FALSE, 16),
    ('442030', 'tb442030.htm', 'Duna',  'Paks',          'HU', FALSE, 17),
    ('442031', 'tb442031.htm', 'Duna',  'Baja',          'HU', FALSE, 18),
    ('442032', 'tb442032.htm', 'Duna',  'Mohács',        'HU', FALSE, 19),
    -- Tisza
    ('444226', 'tb444226.htm', 'Tisza', 'Tiszabecs',     'HU', FALSE, 20),
    ('444503', 'tb444503.htm', 'Tisza', 'Tivadar',       'HU', FALSE, 21),
    ('444227', 'tb444227.htm', 'Tisza', 'Vásárosnamény', 'HU', FALSE, 22),
    ('444510', 'tb444510.htm', 'Tisza', 'Záhony',        'HU', FALSE, 23),
    ('444228', 'tb444228.htm', 'Tisza', 'Tokaj',         'HU', FALSE, 24),
    ('444536', 'tb444536.htm', 'Tisza', 'Kisköre felső', 'HU', FALSE, 25),
    ('444537', 'tb444537.htm', 'Tisza', 'Kisköre alsó',  'HU', FALSE, 26),
    ('444229', 'tb444229.htm', 'Tisza', 'Szolnok',       'HU', FALSE, 27),
    ('444230', 'tb444230.htm', 'Tisza', 'Csongrád',      'HU', FALSE, 28),
    ('444574', 'tb444574.htm', 'Tisza', 'Mindszent',     'HU', FALSE, 29),
    ('444231', 'tb444231.htm', 'Tisza', 'Szeged',        'HU', FALSE, 30),
    ('544030', 'tb544030.htm', 'Tisza', 'Újbecse',       'RS', FALSE, 31),
    -- Tavak
    ('442558', 'tb442558.htm', 'Velencei tó', 'Agárd',        'HU', TRUE, 32),
    ('442600', 'tb442600.htm', 'Balaton',     'Balaton átlag', 'HU', TRUE, 33),
    ('442613', 'tb442613.htm', 'Fertő tó',    'Fertőrákos',    'HU', TRUE, 34)
ON CONFLICT (code) DO UPDATE SET
    file_name  = EXCLUDED.file_name,
    river      = EXCLUDED.river,
    name       = EXCLUDED.name,
    country    = EXCLUDED.country,
    is_lake    = EXCLUDED.is_lake,
    sort_order = EXCLUDED.sort_order;
