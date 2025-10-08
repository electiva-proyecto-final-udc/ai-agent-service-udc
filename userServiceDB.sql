--
-- PostgreSQL database dump
--
CREATE DATABASE users_services

\restrict t80Qcx4aC4EIAFIWhaJA607i0GNizwqJ8wq1uaAhCHdSicgHOLPW8xwMFP4JOae

-- Dumped from database version 17.6
-- Dumped by pg_dump version 17.6

-- Started on 2025-10-05 23:58:14

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 2 (class 3079 OID 16579)
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;


--
-- TOC entry 4880 (class 0 OID 0)
-- Dependencies: 2
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 219 (class 1259 OID 16839)
-- Name: document_type; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.document_type (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    code integer NOT NULL,
    name character varying(4),
    description character varying(50)
);


ALTER TABLE public.document_type OWNER TO postgres;

--
-- TOC entry 222 (class 1259 OID 16858)
-- Name: person_profile; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.person_profile (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    document_type_id uuid NOT NULL,
    role_id uuid NOT NULL,
    name character varying(100) NOT NULL,
    surname character varying(100) NOT NULL,
    email character varying(100) NOT NULL,
    document character varying(50) NOT NULL,
    phone_number character varying(20) NOT NULL,
    address text
);


ALTER TABLE public.person_profile OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 16849)
-- Name: role; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.role (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    code integer NOT NULL,
    description character varying(20)
);


ALTER TABLE public.role OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 16876)
-- Name: user_profile; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_profile (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    username character varying(50) NOT NULL,
    password character varying(100) NOT NULL,
    isactive boolean DEFAULT true NOT NULL,
    permissions jsonb DEFAULT '{}'::jsonb NOT NULL,
    person_profile_id uuid
);


ALTER TABLE public.user_profile OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 16901)
-- Name: client_view; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.client_view AS
 SELECT u.id,
    dt.name AS document_type_name,
    dt.description AS document_type_description,
    dt.code AS document_code,
    p.document AS document_number,
    r.description AS role,
    r.code AS role_code,
    p.name,
    p.surname,
    p.email,
    p.phone_number,
    p.address
   FROM (((public.user_profile u
     LEFT JOIN public.person_profile p ON ((u.person_profile_id = p.id)))
     LEFT JOIN public.document_type dt ON ((p.document_type_id = dt.id)))
     LEFT JOIN public.role r ON ((p.role_id = r.id)))
  WHERE ((r.description)::text = 'CLIENT'::text);


ALTER VIEW public.client_view OWNER TO postgres;

--
-- TOC entry 218 (class 1259 OID 16838)
-- Name: document_type_code_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.document_type_code_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.document_type_code_seq OWNER TO postgres;

--
-- TOC entry 4881 (class 0 OID 0)
-- Dependencies: 218
-- Name: document_type_code_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.document_type_code_seq OWNED BY public.document_type.code;


--
-- TOC entry 220 (class 1259 OID 16848)
-- Name: role_code_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.role_code_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.role_code_seq OWNER TO postgres;

--
-- TOC entry 4882 (class 0 OID 0)
-- Dependencies: 220
-- Name: role_code_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.role_code_seq OWNED BY public.role.code;


--
-- TOC entry 224 (class 1259 OID 16896)
-- Name: user_data_view; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.user_data_view AS
 SELECT u.id,
    dt.name AS document_type_name,
    dt.description AS document_type_description,
    dt.code AS document_code,
    p.document AS document_number,
    r.description AS role,
    r.code AS role_code,
    p.name,
    p.surname,
    p.email,
    p.phone_number,
    p.address,
    u.isactive,
    u.permissions
   FROM (((public.user_profile u
     LEFT JOIN public.person_profile p ON ((u.person_profile_id = p.id)))
     LEFT JOIN public.document_type dt ON ((p.document_type_id = dt.id)))
     LEFT JOIN public.role r ON ((p.role_id = r.id)));


ALTER VIEW public.user_data_view OWNER TO postgres;

--
-- TOC entry 4700 (class 2604 OID 16843)
-- Name: document_type code; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_type ALTER COLUMN code SET DEFAULT nextval('public.document_type_code_seq'::regclass);


--
-- TOC entry 4702 (class 2604 OID 16853)
-- Name: role code; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role ALTER COLUMN code SET DEFAULT nextval('public.role_code_seq'::regclass);


--
-- TOC entry 4870 (class 0 OID 16839)
-- Dependencies: 219
-- Data for Name: document_type; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.document_type (id, code, name, description) FROM stdin;
79d490c5-2edb-4da3-b9fa-9099b927e3cf	1	CC	Cédula de Ciudadanía
61898ef1-914a-4435-a122-5f26fe253b1a	2	NIT	Número de Identificación Tributaria
\.


--
-- TOC entry 4873 (class 0 OID 16858)
-- Dependencies: 222
-- Data for Name: person_profile; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.person_profile (id, document_type_id, role_id, name, surname, email, document, phone_number, address) FROM stdin;
176fb0e3-76a7-4594-9ce9-aaac5419fc85	61898ef1-914a-4435-a122-5f26fe253b1a	5bfad0c9-fea8-4c7f-9b54-18808bcf0592	Ana	Gomez	ana.gomez@example.com	2222222222222	3009876543	Carrera 45 #12-34
507b11ee-cddb-4eee-8002-10f21eefc5f8	79d490c5-2edb-4da3-b9fa-9099b927e3cf	896af935-963f-4aa5-8ab9-b01a60e1f65a	Carlos	Ramirez	carlos.ramirez@example.com	3333333333333	3117654321	Avenida 8 #23-45
023acfde-ee96-4cd2-9fc9-b55671d70c41	79d490c5-2edb-4da3-b9fa-9099b927e3cf	31103f67-d949-4770-890d-4c99ee47ab96	Juancho	Perez	juan@j.com	1111111111111	3001234567	Calle 123 #45-67
\.


--
-- TOC entry 4872 (class 0 OID 16849)
-- Dependencies: 221
-- Data for Name: role; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.role (id, code, description) FROM stdin;
31103f67-d949-4770-890d-4c99ee47ab96	1	ADMIN
5bfad0c9-fea8-4c7f-9b54-18808bcf0592	2	CLIENT
896af935-963f-4aa5-8ab9-b01a60e1f65a	3	TECHNICIAN
\.


--
-- TOC entry 4874 (class 0 OID 16876)
-- Dependencies: 223
-- Data for Name: user_profile; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.user_profile (id, username, password, isactive, permissions, person_profile_id) FROM stdin;
642de47b-f762-4e3b-ae5a-f0e22cbd742b	juancho	12345	t	{"PERMISSIONS": "ALL"}	023acfde-ee96-4cd2-9fc9-b55671d70c41
05e45b2f-c2e4-4279-8371-55f81b856b3a	anag	12345	t	{"PERMISSIONS": ""}	176fb0e3-76a7-4594-9ce9-aaac5419fc85
c92f5701-7fc1-4e4f-906c-f479f8020e5d	carlosr	12345	t	{"PERMISSIONS": ""}	507b11ee-cddb-4eee-8002-10f21eefc5f8
\.


--
-- TOC entry 4883 (class 0 OID 0)
-- Dependencies: 218
-- Name: document_type_code_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.document_type_code_seq', 2, true);


--
-- TOC entry 4884 (class 0 OID 0)
-- Dependencies: 220
-- Name: role_code_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.role_code_seq', 3, true);


--
-- TOC entry 4708 (class 2606 OID 16847)
-- Name: document_type document_type_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_type
    ADD CONSTRAINT document_type_code_key UNIQUE (code);


--
-- TOC entry 4710 (class 2606 OID 16845)
-- Name: document_type document_type_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_type
    ADD CONSTRAINT document_type_pkey PRIMARY KEY (id);


--
-- TOC entry 4716 (class 2606 OID 16865)
-- Name: person_profile person_profile_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.person_profile
    ADD CONSTRAINT person_profile_pkey PRIMARY KEY (id);


--
-- TOC entry 4712 (class 2606 OID 16857)
-- Name: role role_code_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role
    ADD CONSTRAINT role_code_key UNIQUE (code);


--
-- TOC entry 4714 (class 2606 OID 16855)
-- Name: role role_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role
    ADD CONSTRAINT role_pkey PRIMARY KEY (id);


--
-- TOC entry 4718 (class 2606 OID 16885)
-- Name: user_profile user_profile_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_pkey PRIMARY KEY (id);


--
-- TOC entry 4719 (class 2606 OID 16866)
-- Name: person_profile person_profile_document_type_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.person_profile
    ADD CONSTRAINT person_profile_document_type_id_fkey FOREIGN KEY (document_type_id) REFERENCES public.document_type(id);


--
-- TOC entry 4720 (class 2606 OID 16871)
-- Name: person_profile person_profile_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.person_profile
    ADD CONSTRAINT person_profile_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.role(id);


--
-- TOC entry 4721 (class 2606 OID 16886)
-- Name: user_profile user_profile_person_profile_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_person_profile_id_fkey FOREIGN KEY (person_profile_id) REFERENCES public.person_profile(id);


-- Completed on 2025-10-05 23:58:14

--
-- PostgreSQL database dump complete
--

\unrestrict t80Qcx4aC4EIAFIWhaJA607i0GNizwqJ8wq1uaAhCHdSicgHOLPW8xwMFP4JOae

