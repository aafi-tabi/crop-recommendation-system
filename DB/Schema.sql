/* ============================================================
   db_CropRecommendation: tables, rules and starting data
   Naming: every table starts with tbl_ (for example tbl_Users).
   Columns use short names (id, name, email, user_id).
   Run the whole script in SSMS. It is safe to run again: it
   drops the six tables first and creates them again.
   ============================================================ */

USE db_CropRecommendation;
GO

/* ---------- 0. Remove old tables (children first) ---------- */
DROP TABLE IF EXISTS tbl_Advice;
DROP TABLE IF EXISTS tbl_RecommendationCrops;
DROP TABLE IF EXISTS tbl_Recommendations;
DROP TABLE IF EXISTS tbl_SoilData;
DROP TABLE IF EXISTS tbl_Crops;
DROP TABLE IF EXISTS tbl_Users;
GO

/* ---------- 1. Create the six tables ---------- */

CREATE TABLE tbl_Users (
    id                INT IDENTITY(1,1) NOT NULL,
    name              VARCHAR(100)      NOT NULL,
    email             VARCHAR(150)      NOT NULL,
    password_hash     VARCHAR(255)      NOT NULL,   -- stores only the bcrypt hash
    role              VARCHAR(20)       NOT NULL,
    CONSTRAINT PK_tbl_Users PRIMARY KEY (id),
    CONSTRAINT UQ_tbl_Users_email UNIQUE (email),
    CONSTRAINT CK_tbl_Users_role CHECK (role IN ('farmer', 'expert', 'admin'))
);
GO

CREATE TABLE tbl_SoilData (
    id                INT IDENTITY(1,1) NOT NULL,
    user_id           INT               NOT NULL,
    n                 FLOAT             NOT NULL,
    p                 FLOAT             NOT NULL,
    k                 FLOAT             NOT NULL,
    ph                FLOAT             NOT NULL,
    temperature       FLOAT             NOT NULL,
    humidity          FLOAT             NOT NULL,
    rainfall          FLOAT             NOT NULL,
    CONSTRAINT PK_tbl_SoilData PRIMARY KEY (id),
    CONSTRAINT FK_tbl_SoilData_user FOREIGN KEY (user_id)
        REFERENCES tbl_Users (id),
    CONSTRAINT CK_tbl_SoilData_ph CHECK (ph BETWEEN 0 AND 14),
    CONSTRAINT CK_tbl_SoilData_humidity CHECK (humidity BETWEEN 0 AND 100)
);
GO

CREATE TABLE tbl_Recommendations (
    id                INT IDENTITY(1,1) NOT NULL,
    soil_id           INT               NOT NULL,
    created_at        DATETIME2         NOT NULL
        CONSTRAINT DF_tbl_Recommendations_created_at DEFAULT SYSUTCDATETIME(),
    CONSTRAINT PK_tbl_Recommendations PRIMARY KEY (id),
    CONSTRAINT UQ_tbl_Recommendations_soil UNIQUE (soil_id),
    CONSTRAINT FK_tbl_Recommendations_soil FOREIGN KEY (soil_id)
        REFERENCES tbl_SoilData (id)
);
GO

CREATE TABLE tbl_Crops (
    id                INT IDENTITY(1,1) NOT NULL,
    name              VARCHAR(100)      NOT NULL,
    description       NVARCHAR(MAX)     NOT NULL
        CONSTRAINT DF_tbl_Crops_description DEFAULT N'',
    CONSTRAINT PK_tbl_Crops PRIMARY KEY (id),
    CONSTRAINT UQ_tbl_Crops_name UNIQUE (name)
);
GO

CREATE TABLE tbl_RecommendationCrops (
    id                INT IDENTITY(1,1) NOT NULL,
    recommendation_id INT               NOT NULL,
    crop_id           INT               NOT NULL,
    score             FLOAT             NOT NULL,
    CONSTRAINT PK_tbl_RecommendationCrops PRIMARY KEY (id),
    CONSTRAINT FK_tbl_RecommendationCrops_recommendation
        FOREIGN KEY (recommendation_id)
        REFERENCES tbl_Recommendations (id)
        ON DELETE CASCADE,
    CONSTRAINT FK_tbl_RecommendationCrops_crop
        FOREIGN KEY (crop_id)
        REFERENCES tbl_Crops (id),
    CONSTRAINT UQ_tbl_RecommendationCrops_pair
        UNIQUE (recommendation_id, crop_id),
    CONSTRAINT CK_tbl_RecommendationCrops_score
        CHECK (score BETWEEN 0 AND 1)
);
GO

CREATE TABLE tbl_Advice (
    id                INT IDENTITY(1,1) NOT NULL,
    recommendation_id INT               NOT NULL,
    expert_id         INT               NOT NULL,
    text              NVARCHAR(2000)    NOT NULL,
    created_at        DATETIME2         NOT NULL
        CONSTRAINT DF_tbl_Advice_created_at DEFAULT SYSUTCDATETIME(),
    CONSTRAINT PK_tbl_Advice PRIMARY KEY (id),
    CONSTRAINT FK_tbl_Advice_recommendation FOREIGN KEY (recommendation_id)
        REFERENCES tbl_Recommendations (id)
        ON DELETE CASCADE,
    CONSTRAINT FK_tbl_Advice_expert FOREIGN KEY (expert_id)
        REFERENCES tbl_Users (id)
);
GO

/* ---------- 2. Crop rows (names match the model labels exactly) ---------- */

INSERT INTO tbl_Crops (name, description) VALUES
('apple',       N'Fruit crop'),
('banana',      N'Fruit crop'),
('blackgram',   N'Pulse crop'),
('chickpea',    N'Pulse crop'),
('coconut',     N'Plantation crop'),
('coffee',      N'Plantation crop'),
('cotton',      N'Fibre crop'),
('grapes',      N'Fruit crop'),
('jute',        N'Fibre crop'),
('kidneybeans', N'Pulse crop'),
('lentil',      N'Pulse crop'),
('maize',       N'Cereal crop'),
('mango',       N'Fruit crop'),
('mothbeans',   N'Pulse crop'),
('mungbean',    N'Pulse crop'),
('muskmelon',   N'Fruit crop'),
('orange',      N'Fruit crop'),
('papaya',      N'Fruit crop'),
('pigeonpeas',  N'Pulse crop'),
('pomegranate', N'Fruit crop'),
('rice',        N'Cereal crop'),
('watermelon',  N'Fruit crop');
GO

/* ---------- 3. Sample users (passwords are bcrypt hashes) ----------
   admin@example.com   password: Admin@123
   expert@example.com  password: Expert@123
   farmer@example.com  password: Farmer@123
   Change or delete these before the final submission.            */

INSERT INTO tbl_Users (name, email, password_hash, role) VALUES
('Sample Admin',  'admin@example.com',  '$2b$12$Faf2WRhNFLSQ6lhxTv3t6.POUCK3Kr2mzxTaWYzQTWG8gHMwUbWFG', 'admin'),
('Sample Expert', 'expert@example.com', '$2b$12$YbcPer1oYDvAHkVOyBrEV.fFpvF0iEtZkT01jXFN2i86TsY4t1XZy', 'expert'),
('Sample Farmer', 'farmer@example.com', '$2b$12$Kqo9GQiCEEzjQetUZeXWH.eCEUtklITuGUgPikXqJ6PdjJSEPIQ/.', 'farmer');
GO

/* ---------- 4. Quick check ---------- */
SELECT COUNT(*) AS crop_count FROM tbl_Crops;     -- expect 22
SELECT name, role FROM tbl_Users;   -- expect 3 rows
GO