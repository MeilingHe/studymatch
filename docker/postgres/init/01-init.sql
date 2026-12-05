--
-- PostgreSQL database dump
--

\restrict vWQJ4t3nNGIpWTmVljAH3kieHRRM76pmAYhldvy17YSH5lJFrYxzxSNqYSkhdag

-- Dumped from database version 17.11 (Debian 17.11-1.pgdg13+2)
-- Dumped by pg_dump version 17.11 (Debian 17.11-1.pgdg13+2)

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: programs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.programs (
    id integer NOT NULL,
    university_id integer NOT NULL,
    program_name character varying(255) NOT NULL,
    degree character varying(100) NOT NULL,
    duration_semesters integer,
    credits integer,
    start_semester character varying(100),
    language character varying(100),
    admission_type character varying(100),
    application_deadline character varying(255),
    source_url character varying(1000) NOT NULL,
    last_checked timestamp with time zone
);


--
-- Name: programs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.programs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: programs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.programs_id_seq OWNED BY public.programs.id;


--
-- Name: universities; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.universities (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    short_name character varying(100) NOT NULL
);


--
-- Name: universities_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.universities_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: universities_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.universities_id_seq OWNED BY public.universities.id;


--
-- Name: programs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programs ALTER COLUMN id SET DEFAULT nextval('public.programs_id_seq'::regclass);


--
-- Name: universities id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.universities ALTER COLUMN id SET DEFAULT nextval('public.universities_id_seq'::regclass);


--
-- Data for Name: programs; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.programs (id, university_id, program_name, degree, duration_semesters, credits, start_semester, language, admission_type, application_deadline, source_url, last_checked) FROM stdin;
15	7	Technische Informatik	Master of Science	4	\N	Sommer- und Wintersemester	German and English	zulassungsfrei	\N	https://www.uni-hannover.de/studium/studienangebot/info/studiengang/detail/technische-informatik-1	2026-12-01 16:13:16.92859+00
10	5	Informatik	Master of Science	4	\N	Sommer- und Wintersemester	German (some courses in English)	zulassungsfrei	\N	https://www.tu-darmstadt.de/studieren/studieninteressierte/studienangebot_studiengaenge/studiengang_184129.de.jsp	2026-12-01 16:12:55.231465+00
7	4	Informatik	Master of Science	4	120	Sommer- und Wintersemester	German	zulassungsbeschränkt	Wintersemester: 15. Juli; Sommersemester: 15. Januar	https://www.sle.kit.edu/vorstudium/master-informatik.php	2026-12-01 16:13:22.90695+00
11	5	IT Security	Master of Science	4	\N	Sommer- und Wintersemester	English (some courses in German)	zulassungsfrei	\N	https://www.tu-darmstadt.de/studieren/studieninteressierte/studienangebot_studiengaenge/studiengang_341504.de.jsp	2026-12-01 16:12:55.454174+00
12	6	Informatik	Master of Science	4	\N	Sommer- und Wintersemester	German	zulassungsfrei	\N	https://www.tu-braunschweig.de/studienangebot/informatik-master	2026-12-01 16:12:59.999833+00
8	4	Computational and Data Science	Master of Science	4	120	Sommer- und Wintersemester	English	zulassungsfrei	Wintersemester: 15. Juli; Sommersemester: 15. Januar	https://www.sle.kit.edu/vorstudium/master-computational-data-science.php	2026-12-01 16:13:23.13967+00
13	6	Data Science	Master of Science	4	\N	Sommer- und Wintersemester	English	zulassungsbeschränkt	\N	https://www.tu-braunschweig.de/studienangebot/data-science-master	2026-12-01 16:13:00.230204+00
1	1	Computer Science (Informatik)	Master of Science	4	120	Sommer- und Wintersemester	English	zulassungsfrei	\N	https://www.tu.berlin/studieren/studienangebot/gesamtes-studienangebot/studiengang/computer-science-informatik-m-sc	2026-12-01 16:13:04.836773+00
16	8	Informatik	Master of Science	4	\N	Sommer- und Wintersemester	German	\N	Wintersemester: 15. Mai – 15. Juli; Sommersemester: 1. Dezember – 15. Januar	https://www.uni-stuttgart.de/studium/studienangebot/Informatik-M.Sc./	2026-12-01 16:11:36.652463+00
9	1	Computer Engineering	Master of Science	4	120	Sommer- und Wintersemester	German	zulassungsfrei	\N	https://www.tu.berlin/studieren/studienangebot/gesamtes-studienangebot/studiengang/computer-engineering-m-sc	2026-12-01 16:13:05.075133+00
5	3	Informatik	Master of Science	4	120	Sommer- und Wintersemester	German and English	zulassungsfrei	\N	https://www.rwth-aachen.de/cms/root/studium/vor-dem-studium/studiengaenge/liste-aktuelle-studiengaenge/studiengangbeschreibung/~bcfg/informatik-m-sc/	2026-12-01 16:13:10.269539+00
6	3	Software Systems Engineering	Master of Science	4	120	Wintersemester	English	zulassungsfrei	\N	https://www.rwth-aachen.de/cms/root/studium/vor-dem-studium/studiengaenge/liste-aktuelle-studiengaenge/studiengangbeschreibung/~bnhr/software-systems-engineering-m-sc/	2026-12-01 16:13:11.202805+00
17	8	Software Engineering	Master of Science	4	\N	Sommer- und Wintersemester	German	\N	Wintersemester: 15. Mai – 15. Juli; Sommersemester: 1. Dezember – 15. Januar	https://www.uni-stuttgart.de/studium/studienangebot/Software-Engineering-M.Sc.-00001/	2026-12-01 16:11:37.207901+00
4	2	Informatik	Master of Science	4	120	Sommer- und Wintersemester	English	eignungsverfahren	Wintersemester: 01.02. – 31.05. Sommersemester: 01.10. – 30.11.	https://www.tum.de/studium/studienangebot/detail/informatik-master-of-science-msc	2026-12-01 16:12:34.439152+00
3	2	Data Engineering and Analytics	Master of Science	4	120	Sommer- und Wintersemester	English	eignungsverfahren	Wintersemester: 01.02. – 31.05. Sommersemester: 01.10. – 30.11.	https://www.tum.de/studium/studienangebot/detail/data-engineering-and-analytics-master-of-science-msc	2026-12-01 16:12:34.73293+00
18	9	Computer Science	Master of Science	4	\N	Sommer- und Wintersemester	English	zulassungsfrei mit Eignungsfeststellung	\N	https://tu-dresden.de/studium/vor-dem-studium/studienangebot/sins/sins_studiengang?autoid=73&set_language=de	2026-12-01 16:12:48.287725+00
19	9	Medieninformatik	Master of Science	4	\N	Sommer- und Wintersemester	German	zulassungsfrei mit Eignungsfeststellung	\N	https://tu-dresden.de/studium/vor-dem-studium/studienangebot/sins/sins_studiengang?autoid=85&set_language=de	2026-12-01 16:12:49.112959+00
14	7	Informatik	Master of Science	4	\N	Sommer- und Wintersemester	German and English	zulassungsbeschränkt	\N	https://www.uni-hannover.de/studium/studienangebot/info/studiengang/detail/informatik-1	2026-12-01 16:13:16.335873+00
\.


--
-- Data for Name: universities; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.universities (id, name, short_name) FROM stdin;
1	Technische Universität Berlin	TU Berlin
2	Technische Universität München	TUM
3	RWTH Aachen University	RWTH Aachen
4	Karlsruher Institut für Technologie	KIT
5	Technische Universität Darmstadt	TU Darmstadt
6	Technische Universität Braunschweig	TU Braunschweig
7	Leibniz Universität Hannover	LUH
8	Universität Stuttgart	Uni Stuttgart
9	Technische Universität Dresden	TU Dresden
\.


--
-- Name: programs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.programs_id_seq', 19, true);


--
-- Name: universities_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.universities_id_seq', 9, true);


--
-- Name: programs programs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programs
    ADD CONSTRAINT programs_pkey PRIMARY KEY (id);


--
-- Name: programs programs_source_url_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programs
    ADD CONSTRAINT programs_source_url_key UNIQUE (source_url);


--
-- Name: universities universities_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.universities
    ADD CONSTRAINT universities_name_key UNIQUE (name);


--
-- Name: universities universities_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.universities
    ADD CONSTRAINT universities_pkey PRIMARY KEY (id);


--
-- Name: universities universities_short_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.universities
    ADD CONSTRAINT universities_short_name_key UNIQUE (short_name);


--
-- Name: programs programs_university_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programs
    ADD CONSTRAINT programs_university_id_fkey FOREIGN KEY (university_id) REFERENCES public.universities(id);


--
-- PostgreSQL database dump complete
--

\unrestrict vWQJ4t3nNGIpWTmVljAH3kieHRRM76pmAYhldvy17YSH5lJFrYxzxSNqYSkhdag