BEGIN;

CREATE TABLE IF NOT EXISTS public.equipements (
    id_equipement TEXT PRIMARY KEY,
    piece TEXT NOT NULL,
    "etat/mesure" TEXT,
    horodatage_etat TIMESTAMPTZ,
    unite TEXT,
    CONSTRAINT equipements_etat_mesure_check CHECK (
        "etat/mesure" IN ('ON', 'OFF')
        OR (id_equipement ~ '^temperature_' AND "etat/mesure" ~ '^-?[0-9]+([.][0-9]+)?$')
    )
);

CREATE TABLE IF NOT EXISTS public.mesures_temperature (
    id_capteur TEXT NOT NULL,
    horodatage TIMESTAMPTZ NOT NULL,
    valeur NUMERIC NOT NULL,
    unite TEXT NOT NULL,
    PRIMARY KEY (id_capteur, horodatage)
);

CREATE TABLE IF NOT EXISTS public.evenements_mouvement (
    id_capteur TEXT NOT NULL,
    horodatage TIMESTAMPTZ NOT NULL,
    valeur TEXT NOT NULL CHECK (valeur IN ('ON', 'OFF')),
    PRIMARY KEY (id_capteur, horodatage)
);

CREATE TABLE IF NOT EXISTS public.evenements_porte (
    id_capteur TEXT NOT NULL CHECK (id_capteur IN ('porte_salon', 'porte_chambre')),
    horodatage TIMESTAMPTZ NOT NULL,
    valeur TEXT NOT NULL CHECK (valeur IN ('ON', 'OFF')),
    PRIMARY KEY (id_capteur, horodatage)
);

CREATE TABLE IF NOT EXISTS public.commandes_actionneurs (
    id_equipement TEXT NOT NULL REFERENCES public.equipements(id_equipement),
    horodatage TIMESTAMPTZ NOT NULL,
    valeur TEXT NOT NULL CHECK (valeur IN ('ON', 'OFF')),
    PRIMARY KEY (id_equipement, horodatage)
);

CREATE TABLE IF NOT EXISTS public.alertes (
    id_alerte BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_message TEXT NOT NULL UNIQUE,
    id_equipement TEXT NOT NULL,
    piece TEXT NOT NULL CHECK (piece IN ('salon', 'chambre')),
    type_evenement TEXT NOT NULL CHECK (type_evenement IN ('ouverture_porte', 'mouvement')),
    horodatage TIMESTAMPTZ NOT NULL,
    message TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS alertes_horodatage_idx
    ON public.alertes (horodatage DESC, id_alerte DESC);

INSERT INTO public.equipements (id_equipement, piece, unite)
VALUES
    ('temperature_salon', 'salon', '°C'),
    ('mouvement_salon', 'salon', NULL),
    ('porte_salon', 'salon', NULL),
    ('lampe_salon', 'salon', NULL),
    ('ventilateur_salon', 'salon', NULL),
    ('temperature_chambre', 'chambre', '°C'),
    ('mouvement_chambre', 'chambre', NULL),
    ('porte_chambre', 'chambre', NULL),
    ('lampe_chambre', 'chambre', NULL),
    ('ventilateur_chambre', 'chambre', NULL)
ON CONFLICT (id_equipement) DO NOTHING;

COMMIT;
