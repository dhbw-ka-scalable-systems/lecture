---
title: "Skalierbare Systeme - Architekturstile"
topic: "scalable_systems_1_5"
author: "Silas Schnurr"
theme: "metropolis"
fonttheme: "structurebold"
fontsize: 12pt
urlcolor: BrickRed
linkcolor: BrickRed
aspectratio: 169
lang: de-DE
numbersections: true
plantuml-format: svg
toc: true
section-titles: true
...

# Grundbegriffe

## Was ist ein Architekturstil?

Die Grundstruktur eines Systems: Welche Teile gibt es, wie sind sie geschnitten, wie reden sie miteinander?

- **Baustein:** Load Balancer, Queue, Cache (Vorlesung 1)
- **Pattern:** Lösung für ein Teilproblem: Outbox, Circuit Breaker, Saga
- **Stil:** Struktur des Ganzen: Schichten, Microservices, Event-Driven (reale Systeme mischen Stile)

## Vier Faktoren eines Stils

1. **Schnitt:** Nach welchem Kriterium ist der Code zerlegt: nach Technik oder nach Fachlichkeit?
2. **Deployment:** Wie viele unabhängig deploybare Einheiten gibt es: eine oder viele?
3. **Daten:** Eine gemeinsame Datenbank oder Daten je Teil?
4. **Kommunikation:** Methodenaufruf, synchroner Aufruf über das Netz oder asynchrone Nachricht?

\rightarrow{} Die vier Antworten zusammen sind der Stil

> Dieselben vier Fragen helfen, ein fremdes System in der ersten Woche einzuordnen

## Schnitt (Beispiel Anmeldesystem für Lehrveranstaltungen)

```{.plantuml height=70%}
@startuml
skinparam defaultFontSize 15
skinparam ranksep 20
skinparam nodesep 15
rectangle "Fachlich partitioniert" {
  rectangle "Kurse\nUI, Logik,\nDaten" as F1
  rectangle "Anmeldung\nUI, Logik,\nDaten" as F2
  rectangle "Benachrichtigung\nLogik, Daten" as F3
  F1 -> F2
  F2 -> F3
}
rectangle "Technisch partitioniert" {
  rectangle "Presentation\nKurs-, Anmelde-, Mail-Controller" as T1
  rectangle "Business\nKurs-, Anmelde-, Mail-Service" as T2
  rectangle "Persistence\nKurs-, Anmelde-, Mail-Repository" as T3
  T1 --> T2
  T2 --> T3
}
@enduml
```

- Fachlich: Eine Änderung bleibt meist in einem Teil
- Technisch: Ein Feature berührt alle Schichten

## Kopplung

> Wie viel muss sich an A ändern, wenn B sich ändert?
> Was passiert mit A, wenn B ausfällt?

- **Code:** A importiert B und kennt dessen Datenstrukturen
- **Daten:** A und B schreiben dieselbe Tabelle
- **Zeit:** A wartet synchron auf B; ist B langsam, ist A langsam
- **Deployment:** A und B können nur gemeinsam ausgeliefert werden

\rightarrow{} Kopplung ist nicht schlecht; sie soll dort liegen, wo sie günstig ist: innerhalb einer Fachlichkeit, nicht quer darüber

## Kohäsion

> Wie sehr gehört zusammen, was in einem Teil zusammenliegt?

- **Hoch**: Das Modul "Anmeldung" enthält alles, was eine Anmeldung ausmacht: Regeln, Plätze, Status
- **Niedrig**: Ein Modul "Utils" mit Datumsformatierung, PDF-Export und Mailversand

Prüffrage: Wenn sich eine Regel ändert, zum Beispiel die Anmeldefrist, wie viele Teile muss ich anfassen?

\rightarrow{} Faustregel: hohe Kohäsion innen, lose Kopplung außen

## Wiederholung Vorlesung 3: Anmeldesystem für Lehrveranstaltungen

```{.plantuml height=85%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam ranksep 25
skinparam nodesep 15
actor "Studierende" as S
[CDN] as CDN
rectangle "Anmeldedienst, zustandslos,\nn Instanzen hinter Load Balancer" {
  [API] as API
}
database "Cache\nKursliste,\nRestplätze" as C
database "PostgreSQL\nPlätze per Constraint,\nStandort als Tenant-ID" as DB
[Outbox-Poller] as P
cloud "Mail-Dienst" as M
S --> CDN : Seite, Skripte
S --> API : anmelden
API --> C : lesen
API --> DB : eine Transaktion
DB -right-> P : liest
P -right-> M : at-least-once
@enduml
```

## Aufgabe 1: Kopplung finden

**Arbeitszeit: 5 Minuten**

1. Welche Kopplungen seht ihr in der Skizze? Benennt für jede die Art: Code, Daten, Zeit, Deployment
2. Welche davon ist gewollt, welche würde euch beim Wachsen des Systems stören?

**Ziel**: eine Kopplung finden, die ihr auflösen würdet, mit Begründung

<!-- Erwartung: API-DB zeitlich und über Daten gekoppelt (gewollt, Transaktion); API-Mail über Outbox zeitlich entkoppelt (gewollt);
API-Cache zeitlich gekoppelt, aber degradierbar; alles ein Deployment. Stören würde beim Wachsen: alles in einem Prozess, ein Release. -->

## Bewertungsmaßstab

Wieder die Qualitätsattribute aus Vorlesung 3, zum Beispiel:

- Skalierbarkeit und Elastizität, Fehlertoleranz
- Deployability: Wie schnell und wie risikoarm kommt eine Änderung in Produktion?
- Evolvierbarkeit und Testbarkeit
- Einfachheit und Kosten: Entwicklung, Betrieb, Lernaufwand

# Monolithische Stile

## Der Monolith

Beispiel Anmeldesystem aus Vorlesung 3: n Instanzen desselben Builds und eine Datenbank \rightarrow{} ein Monolith

- Eine deploybare Einheit: ein Prozess, ein Build, ein Release
  - Monolith ist ein Deployment-Begriff, kein Urteil über die innere Struktur
- Meist eine Datenbank
- Aufrufe sind Methodenaufrufe: schnell, transaktional, einfach zu debuggen

- **Innere Struktur**: Schichten, fachliche Module oder keine Struktur

\rightarrow{} Die meisten Systeme, in die ihr einsteigt, sind Monolithen, und das ist oft richtig so

## Beispiel: Die Anmeldefrist steht an drei Stellen

Angenommen, das Anmeldesystem wurde schnell gebaut, ohne feste Struktur:

- Der Controller prüft die Anmeldefrist, bevor er die Anmeldung speichert
- Die Montagsliste fürs Prüfungsamt filtert in ihrer SQL-Abfrage noch einmal nach der Frist
- Das Mail-Template nennt die Frist als festen Text

Neue Anforderung: Nachmeldungen sind bis drei Tage nach Fristende erlaubt

**Frage:** Woher wisst ihr, dass es nur diese drei Stellen sind, und wo sollte die Regel stehen?

<!-- Erwartung: Niemand weiß es sicher, mindestens eine Stelle wird vergessen, weil die Regel keinen festen Ort hat. Überleitung: Schichten geben ihr einen, die Business-Schicht. Begriff: Die Anmeldefrist ist die Zeit, in der man sich anmelden kann; der Stichtag aus Vorlesung 3 ist der Tag, an dem die Anmeldung öffnet. -->

## Schichtenarchitektur (Layered)

```{.plantuml height=56%}
@startuml
skinparam defaultFontSize 15
skinparam ranksep 18
rectangle "Presentation\nController, Views, REST-Endpunkte" as P
rectangle "Business\nFachregeln: Platzvergabe, Anmeldefrist, Mandanten" as B
rectangle "Persistence\nRepositories, SQL" as D
database "Datenbank" as DB
P --> B
B --> D
D --> DB
note right of B
  Aufrufe nur von oben nach unten.
  Jede Schicht kennt nur die darunter.
end note
@enduml
```

**Löst:** Fachregeln haben einen festen Ort, die Business-Schicht; Controller, Montagsliste und Mail fragen dort nach

## Schichten: Spielregeln

- **Geschlossene Schichten** (Standard): Jede Anfrage durchläuft alle Schichten
- **Offene Schichten** dürfen übersprungen werden
- Schicht ≠ Tier: Schichten sind logisch (Code), Tiers physisch (Deployment) \rightarrow{} drei Schichten passen auf einen Server
- Sinkhole-Antipattern vermeiden: Schichten reichen nur durch, ohne etwas zu tun; wenn das die Regel ist, sind es zu viele Schichten

## Schichten: Stärken und Schwächen

**Stärken:** einfach zu verstehen, schnell gestartet, jedes Framework unterstützt es\
\rightarrow{} Gut für kleine Teams, erste Versionen und Domänen, die noch nicht verstanden sind

**Schwächen:** technisch partitioniert: Ein Feature berührt alle Schichten

- Teams nach Schichten (Frontend, Backend, Datenbank) müssen jede Änderung koordinieren
- Skalierung und Deployment nur als Ganzes
- Mit der Zeit wachsen Querverbindungen, aus Schichten wird ein Big Ball of Mud

## Beispiel: Die Abmeldung kommt dazu

Angenommen, das Anmeldesystem ist ein zwei Jahre alter Schichten-Monolith. Neu: Abmeldung mit Platzfreigabe, dafür bekommt die Tabelle `anmeldung` einen Status

- Der Mail-Service liest `anmeldung` direkt und verschickt Erinnerungen
- Die Statistik macht Joins über alle Tabellen und zählt belegte Plätze
- Der Kurs-Service ruft interne Methoden der Anmeldung auf

**Frage:** Was geht kaputt, ohne dass Compiler oder Tests es melden?

<!-- Erwartung: Erinnerungen gehen auch an Abgemeldete, die Statistik zählt freie Plätze als belegt, und niemand kann sicher sagen, was noch betroffen ist. Überleitung: Der Zustand hat einen Namen (Big Ball of Mud), die Antwort ist der Modulith: fachliche Module mit durchgesetzten Grenzen. -->

## Big Ball of Mud

Der Zustand aus dem Beispiel hat einen Namen

Kein erkennbarer Stil: Jeder Teil kennt jeden, Daten werden überall geändert

- Entsteht nicht durch Absicht, sondern durch tausend kleine Abkürzungen unter Zeitdruck
- Das Problem ist das Fehlen durchgesetzter Grenzen

> Gilt auch für KI-generierten Code: Ohne Regeln nimmt das Werkzeug jede Abkürzung, die der Code erlaubt

## Modular Monolith (Modulith)

Fachliche Module mit klaren öffentlichen Schnittstellen, ein Deployment

- Jedes Modul hat eine kleine öffentliche API, der Rest ist privat
- Eine Datenbank, aber ein Schema je Modul; Zugriff nur über das besitzende Modul
- Module reden über Schnittstellen oder In-Process-Events, nicht über Datenbank-Joins

**Löst:** Die Abmeldung bleibt im Modul Anmeldung, solange dessen API stabil bleibt; die anderen hängen an der API, nicht an den Tabellen

## Modulith: Grenzen durchsetzen

Grenzen, die nur in der Doku stehen, erodieren beim ersten Zeitdruck

- **Compiler und Build**: getrennte Packages oder Projekte, Sichtbarkeiten (`internal`, package-private)
- **Architekturtests**: ArchUnit prüft "Anmeldung greift nicht auf Benachrichtigung.intern zu" in der CI
- **Reviews**: "Warum braucht dieses Modul jenes?"
- **Nutzen**: Grenzen, die später Service-Grenzen werden können, ohne heute den Preis des Netzwerks zu zahlen

## Das Anmeldesystem als Modulith

```{.plantuml height=85%}
@startuml
skinparam defaultFontSize 15
skinparam ranksep 30
skinparam nodesep 25
actor "Studierende" as S
rectangle "Anmeldesystem, ein Deployment" {
  [Kurskatalog] as K
  [Anmeldung] as A
  [Standorte] as T
  [Benachrichtigung] as N
}
database "PostgreSQL\nein Schema je Modul,\nZugriff nur über das eigene Modul" as DB
cloud "Mail-Dienst" as M
S --> K : Kurse ansehen
S --> A : anmelden
A -> K : Kurs lesen (API)
A -> T : Mandant prüfen (API)
A ..> N : Ereignis "Anmeldung bestätigt"\n(in-process)
K --> DB
A --> DB
T --> DB
N --> DB
N --> M : Outbox, at-least-once
@enduml
```

## Beispiel: die Platzvergabe testen

Die Regeln stehen jetzt an einem Ort, in der Business-Schicht des Moduls Anmeldung:

- Die Business-Schicht ruft das PostgreSQL-Repository direkt auf
- Ein Test der Platzvergabe braucht deshalb eine laufende Datenbank
- Der Testlauf dauert Minuten, also wird nicht jede Regel getestet
- Nebenbei: Der Mail-Dienst soll gewechselt werden

**Frage:** Was muss sich ändern, damit "Kurs voll, Anmeldung abgelehnt" in Millisekunden testbar ist?

<!-- Erwartung: Die Entscheidung darf die Datenbank nicht kennen; im Test steht an deren Stelle eine Attrappe. Überleitung: Ports and Adapters. Der Unterschied zu Schichten ist die Richtung der Abhängigkeit: Der Fachkern definiert die Ports, die Technik hängt an ihm, nicht umgekehrt. Rückfrage "Plätze per Constraint?": Der Constraint sichert gleichzeitige Anmeldungen ab und braucht einen Integrationstest; Entscheidung und Meldung stehen im Fachkern und sind ohne Datenbank testbar. -->

## Ports and Adapters (Hexagonal)

```{.plantuml height=49%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam ranksep 30
rectangle "Adapter (eingehend)" {
  [REST-Controller] as R
  [Scheduler / CLI] as C
}
rectangle "Fachkern Anmeldung\nPlatzvergabe, Regeln\nkennt weder HTTP noch SQL" as H
rectangle "Adapter (ausgehend)" {
  [PostgreSQL-Repository] as P
  [In-Memory-Repository (Test)] as T
  [Mail-Adapter] as M
}
R --> H : Port "Anmelden"
C --> H : Port "Anmelden"
H --> P : Port "Plätze"
H --> T : Port "Plätze"
H --> M : Port "Benachrichtigen"
@enduml
```

Fachlichkeit innen, Technik außen \rightarrow{} testbar ohne Infrastruktur, Technik austauschbar

**Löst:** Die Platzvergabe läuft im Test gegen das In-Memory-Repository; ein neuer Mail-Dienst heißt neuer Adapter

## Grenzen des Monolithen

- **Deployment:** Jedes Release enthält alles \rightarrow{} ein Fehler in der Statistik blockiert das Anmelde-Feature
- **Teams:** Ab etwa drei bis vier Teams auf einem Code-Stand steigt der Koordinationsaufwand: Merge, Release, Testlauf
- **Last:** Alle Teile skalieren gemeinsam, auch wenn nur die Anmeldung Last hat
- **Technologie:** eine Sprache, eine Laufzeit, ein Upgrade-Zyklus
- **Fehlerisolation:** Ein Speicherleck legt alles lahm

**Frage:** Mehrere Teams, Stichtag in zwei Wochen: Welche Grenze trifft das Anmeldesystem zuerst, und was müsste getrennt laufen?

<!-- Erwartung: Release und Last der Anmeldung getrennt vom Rest. Überleitung: Das geht nur über Verteilung, und die hat einen Preis (nächste Folie); der kleinste Schritt ist service-basiert. -->

# Verteilte Stile

## Verteilen heißt: ein Netzwerk dazwischen

> First Law of Distributed Object Design: Don't distribute your objects (Fowler)

- Aus dem Methodenaufruf wird ein Netzwerkaufruf \rightarrow{} langsamer, kann fehlschlagen, kann doppelt ankommen
- Aus einer Transaktion werden mehrere \rightarrow{} Konsistenz wird zur Entwurfsfrage

\rightarrow{} Verteilung nur mit Grund

## Service-basierte Architektur

```{.plantuml height=44%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam ranksep 30
skinparam nodesep 10
actor Nutzer as U
[Web-UI] as UI
[Kursverwaltung] as K
[Anmeldung] as A
[Reporting] as R
database "Gemeinsame Datenbank" as DB
U --> UI
UI --> K
UI --> A
UI --> R
K --> DB
A --> DB
R --> DB
@enduml
```

- Wenige, grobe fachliche Services, getrennt deploybar, meist mit gemeinsamer Datenbank
- Der pragmatische Mittelweg zwischen Modulith und Microservices

**Löst:** Anmeldung allein ausliefern und skalieren; ein Absturz im Reporting bleibt dort

## Service-basiert: Stärken und Schwächen

**Stärken:** Deployment und Skalierung je Service, ohne Daten zu verteilen; Transaktionen bleiben möglich

- Überschaubarer Betrieb, kein Messaging nötig, Schritt vom Modulith ohne großen Umbau
- Fehlerisolation: Reporting kann abstürzen, die Anmeldung läuft weiter

**Schwächen:** Die gemeinsame Datenbank koppelt: Eine Schemaänderung betrifft alle Services

- Die Last aller Services bündelt sich auf einer Datenbank
- Oft die bessere Wahl als Microservices, wird aber selten so genannt

## Beispiel: eine Spalte, drei Services

Angenommen, das Anmeldesystem läuft service-basiert: drei Teams, eine gemeinsame Datenbank

- Anmeldung und Reporting lesen die Tabelle `kurs` direkt, weil das schneller ging als ein API-Aufruf
- Das Team der Kursverwaltung benennt `kurs.name` in `kurs.titel` um \rightarrow{} beide fallen in Produktion aus
- Seitdem braucht jede Schemaänderung einen Termin mit allen Teams

**Frage:** Wem gehört die Tabelle `kurs`, und was hindert die anderen daran, trotzdem direkt zu lesen?

<!-- Erwartung: genau einem Service, und bisher hindert sie nichts. Eine Regel allein erodiert (siehe "Modulith: Grenzen durchsetzen"); Rechte je Schema sind der kleine Schritt, eine eigene Datenbank je Service erzwingt es. Überleitung: Datenhoheit plus ein Team je Service, das sind Microservices; der Preis folgt. -->

## Microservices

```{.plantuml height=50%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam ranksep 30
skinparam nodesep 10
actor Client as C
[API Gateway] as G
[Service A] as A
database "DB A" as DA
[Service B] as B
database "DB B" as DBB
[Service C] as SC
database "DB C" as DC
queue "Broker" as Q
C --> G
G --> A
G --> B
A --> DA
B --> DBB
SC --> DC
A --> B : REST / gRPC
B ..> Q : Event
Q ..> SC
@enduml
```

- Viele kleine Services, jeder mit eigenen Daten
- Unabhängig deploybar, meist ein Team je Service

**Löst:** `kurs` liegt in der Datenbank des Kursdienstes (bisher Kursverwaltung), kein anderer Service kommt heran; alle anderen fragen seine API oder hören auf Events

## Microservices: Prinzipien

- **Schnitt entlang der Fachlichkeit**: Bounded Context, ein Begriff hat im Service genau eine Bedeutung
- **Datenhoheit**: Nur der Service schreibt seine Daten; andere fragen per API oder hören auf Events
- **Unabhängig** deployen und skalieren; Technologie je Service frei (in der Praxis: wenige erlaubte Stacks)
- **Ein Team** besitzt einen Service, Entwicklung und Betrieb: "you build it, you run it"

> Microservices müssen nicht klein sein, sondern unabhängig (der Begriff "micro" ist historisch)

## Microservices: Kommunikation

**Synchron**: REST oder gRPC; einfach, aber zeitliche Kopplung und Aufrufketten
\rightarrow{} synchron für Fragen ("Wie viele Plätze?")

**Asynchron**: Nachrichten und Ereignisse über einen Broker; entkoppelt, aber Eventual Consistency
\rightarrow{} asynchron für Tatsachen ("Anmeldung bestätigt")

> Nach außen ein System, z. B. durch ein API Gateway

## Beispiel: bezahlt, aber nicht lieferbar

Der Webshop aus Vorlesung 1, hier als drei Services mit je eigener Datenbank:

1. Bestellung: Bestellung angelegt
2. Zahlung: Betrag abgebucht
3. Lager: Artikel nicht lieferbar

Es gibt keine gemeinsame Transaktion, also auch kein gemeinsames Rollback

**Frage:** Wer macht was rückgängig, und wer erfährt überhaupt, dass etwas schiefging?

<!-- Erwartung: Zahlung erstatten, Bestellung stornieren; entweder steuert das ein Koordinator, oder jeder Service reagiert auf Ereignisse. Überleitung: Die nächste Folie nennt das Muster (Saga, Kompensation), die übernächste zeigt beide Varianten. -->

## Microservices: Daten

- **Keine gemeinsame Datenbank**: API-Aufrufe oder lokale Kopien
- **Transaktionen** über Services: kein 2PC, sondern Saga (Transaktionssicherheit durch Kompensation)
- **Datenduplikation**: Der Anmeldedienst speichert Kurs-ID und Kursname, nicht den ganzen Kurs
- **Eventual Consistency**: Daten sind (kurz) inkonsistent

## Saga (Entwurfsmuster): Orchestrierung vs. Choreografie

```{.plantuml height=47%}
@startuml
skinparam defaultFontSize 18
skinparam ranksep 25
skinparam nodesep 10
rectangle "Choreografie" {
  [Bestellung ] as B2
  queue "Events" as Q
  [Zahlung ] as Z2
  [Lager ] as L2
  B2 --> Q : BestellungAngelegt
  Q --> Z2
  Z2 --> Q : ZahlungGebucht
  Q --> L2
  L2 --> Q : NichtLieferbar
  Q --> Z2 : erstatten
}
rectangle "Orchestrierung" {
  [Orchestrator\n"Bestellung abschließen"] as O
  [Bestellung] as B1
  [Zahlung] as Z1
  [Lager] as L1
  O --> B1 : 1. anlegen
  O --> Z1 : 2. abbuchen
  O --> L1 : 3. reservieren
  O ..> Z1 : bei Fehler:\nerstatten
}
@enduml
```

**Löst:** Lokale Transaktion je Service; bei einem Fehler Kompensation statt Rollback: Zahlung erstatten (im Bild), Bestellung stornieren

- Orchestrierung: Ablauf an einer Stelle, Koordinator koppelt
- Choreografie: entkoppelt, Ablauf nirgends sichtbar

## Microservices: der Preis

- **Verteilte Komplexität**: Netzwerk, Teilausfälle, Debugging über Service-Grenzen, Versionierung von Schnittstellen
- **Betrieb**: Pipeline, Monitoring, Secrets, Security je Service
- **Organisation**: braucht Teams, die Services besitzen
- Risiko eines **verteilten Monolithen**: viele Services, die nur gemeinsam deploybar sind \rightarrow{} alle Nachteile, kein Vorteil

> Wann nicht: kleines Team, unklare Domäne, Start eines Produkts, keine Betriebserfahrung

## Das Anmeldesystem als Microservices

```{.plantuml height=85%}
@startuml
skinparam defaultFontSize 15
skinparam ranksep 30
skinparam nodesep 20
actor "Studierende" as S
[API Gateway\nAuth, Limits, Routing] as G
[Kursdienst] as K
database "Kurse-DB" as KD
[Anmeldedienst] as A
database "Anmeldungen-DB\nPlätze per Constraint" as AD
[Identität und Standorte] as I
database "Standorte-DB" as ID
queue "Broker" as Q
[Benachrichtigungsdienst] as N
cloud "Mail-Dienst" as M
S --> G
G --> K
G --> A
G --> I : Token prüfen
A -> K : Kurs lesen (sync)
A --> AD
K --> KD
I --> ID
A ..> Q : "Anmeldung bestätigt"\n(Outbox)
Q ..> N
N --> M
@enduml
```

## Was wurde schwerer?

- Was passiert, wenn der Kurs gelöscht wird, während Anmeldungen laufen? (Kurs und Plätze liegen in zwei Services)
- Vier Deployments, drei Datenbanken, ein Gateway, ein Broker
- Aufrufkette: Gateway \rightarrow{} Anmeldung \rightarrow{} Kurs (jeder Hop kostet Latenz und kann ausfallen)

- Gewonnen: unabhängige Releases und Skalierung; **nötig erst, wenn Teams oder Last das verlangen**

\rightarrow{} Prüfsatz: "Wir brauchen unabhängiges Deployment von X, weil ..."

## Beispiel: ein neuer Schritt im Foto-Upload

Fotodokumentation aus Vorlesung 3. Angenommen, die erste Version ist eine Funktion `fotoVerarbeiten()`:

- Sie prüft auf Schadsoftware, verkleinert, erkennt Text und schreibt in den Suchindex
- Neu gewünscht: Gesichter verpixeln, auch in der Vorschau
- Die Texterkennung ist langsam: Um 17 Uhr stauen sich die Fotos

**Frage:** Wie baut ihr das, damit der nächste neue Schritt kein Umbau wird?

<!-- Erwartung: Schritte trennen, jeder mit klarer Ein- und Ausgabe, langsame Schritte mehrfach. Überleitung: Pipes and Filters. Kurz halten, eine Minute als Zuruf; die Diskussionszeit gehört dem Anmelde-Beispiel danach. Hinweis: Die Lösung aus Vorlesung 3 trennt die Schritte schon, das Beispiel zeigt die naive erste Version. -->

## Pipes and Filters

```{.plantuml height=28%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam nodesep 10
[Upload] as U
[Virenscan] as V
[Verkleinern] as R
[Texterkennung] as O
database "Suchindex" as I
U --> V : Foto
V --> R : geprüft
R --> O : Foto + Vorschau
O --> I : Text
@enduml
```

Daten fließen durch eine Kette **unabhängiger** Schritte; jeder Filter kennt nur seine Ein- und Ausgabe

**Löst:** Verpixeln wird ein neuer Filter direkt nach dem Virenscan; die Texterkennung läuft mehrfach parallel

- **Stärken**: Schritte austauschen, umordnen, parallel ausführen
- **Schwächen**: Zustand und Fehlerbehandlung über Schritte hinweg
- Heute meist als Teil einer Datenpipeline oder eines Event-Driven-Systems

## Beispiel: Was passiert nach der Anmeldung?

```{.plantuml height=46%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam ranksep 45
skinparam nodesep 10
actor "Studierende" as S
[Anmeldung\nanmelden()\n1. Platz vergeben] as A
cloud "Mail-Dienst" as M
[Warteliste] as W
[Statistik] as ST
[Export Prüfungsamt] as E
S --> A : anmelden,\nwartet auf alles
A --> M : 2. Mail senden
A --> W : 3. Warteliste aktualisieren
A --> ST : 4. zählen
A ..> E : 5. neu gewünscht
@enduml
```

Angenommen, `anmelden()` ruft alles selbst auf: Jede neue Reaktion ändert den Kern; hängt der Mail-Dienst, hängt auch die Anmeldung

**Frage:** Worauf davon müssen Studierende warten?

<!-- Erwartung: nur die Platzvergabe, alles andere ist eine Reaktion auf die Tatsache "Anmeldung bestätigt". Überleitung: Ereignis veröffentlichen statt Empfänger aufrufen. Hinweis: In der Lösung aus Vorlesung 3 ist die Mail schon über die Outbox entkoppelt, das Beispiel zeigt die naive Variante. -->

## Event-Driven Architecture (EDA)

```{.plantuml height=40%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam ranksep 40
skinparam nodesep 10
[Produzent] as P
queue "Broker\nTopic" as T
[Konsument A] as A
[Konsument B] as B
[Konsument C\n(später dazugekommen)] as C
P --> T : Ereignis
T --> A
T --> B
T ..> C
note bottom of P
  kennt A, B und C nicht
end note
@enduml
```

Ereignisse statt Aufrufe: "Anmeldung bestätigt" statt "schick eine Mail"

\rightarrow{} Neue Funktion heißt neuer Konsument, ohne den Produzenten anzufassen

**Löst:** Die Anmeldung vergibt den Platz, veröffentlicht "Anmeldung bestätigt" und antwortet sofort; der Export wird ein neuer Konsument

## EDA: Events, Commands, Queues, Topics

**Event:** Es ist etwas passiert; Vergangenheitsform, viele Empfänger, keine Antwort erwartet

**Command:** Tu etwas; ein Empfänger, kann abgelehnt werden

**Queue:** eine Nachricht, ein Konsument, Arbeit verteilen

**Topic oder Log:** eine Nachricht, alle Abonnenten; Log zusätzlich mit Historie und Replay

## EDA: Stärken und Schwächen

**Stärken:**

- lose Kopplung: Konsumenten einzeln skalierbar, Lastspitzen werden gepuffert
- Erweiterung ohne Änderung des Produzenten \rightarrow{} passt zu Systemen, die auf Dinge reagieren

**Schwächen:**

- Der Gesamtablauf steht nirgends sequenziell im Code
- Reihenfolge, Duplikate, verlorene Events, Weiterentwicklung der Event-Formate
- Debugging

## Das Anmeldesystem event-driven

```{.plantuml height=62%}
@startuml
skinparam defaultFontSize 20
skinparam ranksep 14
skinparam nodesep 20
actor "Studierende" as S
rectangle "Kern: synchron, transaktional" {
  [Anmeldung] as A
  database "PostgreSQL\nPlätze + Outbox" as DB
}
[Outbox-Poller] as P
queue "Topic anmeldung.bestaetigt" as T
[Mail] as M
[Warteliste] as W
[Statistik] as ST
[Export Prüfungsamt] as E
S --> A : anmelden, Antwort sofort
A -> DB : eine Transaktion
DB --> P
P --> T
T --> M
T --> W
T --> ST
T ..> E : neu, Kern unverändert
@enduml
```

Die Platzvergabe bleibt eine Frage mit sofortiger Antwort; alles danach ist Reaktion auf eine Tatsache

## Beispiel: wenige Minuten Arbeit am Tag

Angenommen, Mailversand und Exporte laufen auf zwei eigenen Servern:

- An normalen Tagen arbeiten beide zusammen nur wenige Minuten
- Am Stichtag fällt in kurzer Zeit sehr viel an
- Die Server laufen trotzdem rund um die Uhr: bezahlt, gepatcht, überwacht

**Frage:** Wofür zahlen wir in der übrigen Zeit, und bei welchen Teilen des Anmeldesystems wartet niemand auf das Ergebnis?

<!-- Erwartung: für Leerlauf und Betrieb; auf Mail und Export wartet niemand, eine Startverzögerung stört dort nicht. Die Platzvergabe hat dieselbe Lastkurve, aber dort wartet jemand auf die Antwort (Kaltstart, Datenbankverbindungen: Vorlesung 6). Überleitung: Laufzeit an den Anbieter abgeben und pro Aufruf zahlen, das ist Serverless, und meist nur für Teile des Systems. Grenzen und Kostenrechnung kommen in Vorlesung 6. -->

## Serverless und Function as a Service (FaaS)

```{.plantuml height=36%}
@startuml
left to right direction
skinparam defaultFontSize 15
skinparam ranksep 30
skinparam nodesep 10
actor "Studierende" as S
[API Gateway] as G
rectangle "Functions, Laufzeit vom Anbieter betrieben" {
  [anmelden()] as F1
  [kurseListen()] as F2
  [mailSenden()] as F3
  [exportErzeugen()] as F4
}
database "Managed DB" as DB
queue "Event-Bus" as Q
cloud "Mail-Dienst" as M
S --> G
G --> F1
G --> F2
F1 --> DB
F2 --> DB
F1 ..> Q : Event
Q ..> F3
Q ..> F4
F3 --> M
@enduml
```

Der Cloud-Anbieter betreibt die Laufzeit; im Bild das ganze System als Functions

**Löst:** Mailversand und Exporte als Functions: Sie laufen nur bei Aufruf oder Ereignis

- Verantwortung für Skalierung weitergeben, dafür Bezahlung pro Aufruf
- Mischung ist üblich, selten das ganze System: z. B. für Mailversand und Exporte, auf die niemand wartet

# Stile vergleichen und wählen

## Vom Problem zum Stil

\footnotesize

| Problem                         | Stil               | Löst es durch                                   |
| :------------------------------ | :----------------- | :---------------------------------------------- |
| Anmeldefrist an drei Stellen    | Schichten          | fester Ort für Fachregeln                       |
| Abmeldung stört Mail, Statistik | Modular Monolith   | fachliche Module, durchgesetzte Grenzen         |
| Regel nur mit Datenbank testbar | Ports and Adapters | Fachkern ohne Technik, Adapter außen            |
| Ein Release, eine Last für alle | Service-basiert    | Release, Skalierung, Fehlerisolation je Service |
| Spalte umbenannt, zwei Ausfälle | Microservices      | Datenhoheit, ein Team je Service                |
| Bezahlt, aber nicht lieferbar   | Saga (Muster)      | lokale Transaktionen, Kompensation              |
| Neuer Schritt heißt Umbau       | Pipes and Filters  | Kette unabhängiger Schritte                     |
| Anmeldung ruft alles selbst auf | Event-Driven       | Ereignisse statt Aufrufe                        |
| Server fast nur im Leerlauf     | Serverless         | Anbieter betreibt, Zahlung pro Aufruf           |

\normalsize

<!-- Vor der Tabelle abrufen lassen: "Welche Beispiele hatten wir, und welcher Stil hat welches gelöst?" Zwei Minuten zu zweit, erst dann die Folie zeigen. Überleitung zu "Vergleich": Jede dieser Lösungen hat einen Preis. -->

## Vergleich

\footnotesize

| Stil               | Einfach | Deploy | Skalierung | Fehlertoleranz | Evolvierbar | Betrieb  |
| :----------------- | :-----: | :----: | :--------: | :------------: | :---------: | :------: |
| Schichten-Monolith |   +++   |   +    |     +      |       +        |      +      | günstig  |
| Modular Monolith   |   ++    |   +    |     +      |       +        |     ++      | günstig  |
| Service-basiert    |   ++    |   ++   |     ++     |       ++       |     ++      |  mittel  |
| Microservices      |    +    |  +++   |    +++     |      +++       |     +++     |  teuer   |
| Event-Driven       |    +    |   ++   |    +++     |      +++       |     +++     |  teuer   |
| Serverless         |   ++    |  +++   |    +++     |       ++       |     ++      | variabel |

\normalsize

## Erste Woche in einem neuen Projekt: den Stil erkennen

- Wie viele Dinge werden deployt: ein Artefakt oder viele mit eigener Pipeline?
- Wie viele Datenbanken, und wer schreibt in welche Tabelle?
- Wie reden die Teile: Methodenaufruf, HTTP, Nachrichten?
- Wie sind Packages und Repos geschnitten: Controller/Service/Repository oder Kurse/Anmeldung/Mail?

## Wo sollte ein System geschnitten werden?

**Nach Fachlichkeit schneiden**, nicht nach Technik!

**Bounded Context**: Wo wechselt die Bedeutung eines Begriffs? "Kurs" im Katalog (Beschreibung), in der Anmeldung (Plätze), im Prüfungsamt (Note)

\rightarrow{} Was sich gemeinsam ändert, gehört zusammen\
\rightarrow{} Was anders skaliert oder anders oft released wird, darf getrennt sein

> Ein falscher Schnitt lässt sich im Modulith günstig korrigieren, zwischen Services ist die Korrektur teuer

## Stil wählen: Kontextfaktoren

Auswahl eines Stils anhand von

- **Team:** Größe, Anzahl Teams, Betriebserfahrung, Plattform vorhanden?
- **Domäne:** verstanden oder noch in Bewegung? Sind die Grenzen klar?
- **Last:** gleichmäßig oder Spitzen, gleich für alle Teile oder sehr unterschiedlich?
- **Änderungen:** Wie oft, wie unabhängig voneinander, wie risikoreich?
- **Vorgaben:** Budget, Compliance, Cloud oder Rechenzentrum, Bestandssystem

> Standardantwort: Modular Monolith; Abweichung mit Begründung, dokumentiert als ADR

## Aufgabe 2: das Anmeldesystem drei Jahre später

- Das System aus Vorlesung 3 läuft seit drei Jahren als Modulith: Kurskatalog, Anmeldung, Benachrichtigung, Standorte, eine PostgreSQL
- Neu gewünscht: Prüfungsanmeldung mit Notenabruf, Wartelisten mit Nachrückern, Export ans Prüfungsamt, Kursbewertungen
- Inzwischen 25 Entwickler in fünf Teams; Releases blockieren sich gegenseitig, der Testlauf dauert 50 Minuten
- 20 Standorte, davon drei im Ausland; Spitze am Stichtag 60 Anmeldungen pro Sekunde, Requests ein Vielfaches
- Das Prüfungsamt verlangt Prüfungsdaten in einem eigenen, auditierbaren System mit zehn Jahren Historie
- Zwei Standorte verlangen den Betrieb im eigenen Rechenzentrum

## Aufgabe 2: Ziel

1. Welchen Stil wählt ihr für das Gesamtsystem, und welche Teile löst ihr heraus (oder nicht)?
2. Skizze: deploybare Einheiten, Datenhaltung, Kommunikation (synchron oder asynchron)
3. Eine Entscheidung als ADR: Kontext, Optionen, Entscheidung, Konsequenzen
4. Welche Anforderung hat euch am stärksten Richtung Verteilung gedrängt, welche dagegen?

- Nutzung von KI erlaubt: Lasst euch Alternativen und Gegenargumente geben, nicht nur einen Vorschlag
- Danach Besprechung

## Aufgabe 2: Besprechung

- Hat jemand den Modulith behalten? Mit welcher Begründung?
- Welcher Teil wurde zuerst herausgelöst, und warum?
- Wo ist die Platzvergabe, und woher kommt die Transaktionssicherheit?
- Wie kommt das Prüfungsamt an seine Daten: Aufruf, Event, Replikation, eigener Service?
- Was hat "eigenes Rechenzentrum" geändert: den Stil, das Deployment oder nur die Konfiguration?
- Welche Sätze der Aufgabe kennt ihr als Beispiel von heute, und welcher Stil gehörte dazu?
- Was hat die KI vorgeschlagen, und wo habt ihr widersprochen?

<!-- Erwartung zur vorletzten Frage: "Releases blockieren sich, Testlauf 50 Minuten" = Grenzen des Monolithen (service-basiert); "Export ans Prüfungsamt", Benachrichtigung und "Spitze am Stichtag" = "Was passiert nach der Anmeldung?" (Event-Konsumenten, entkoppelt und am Stichtag unkritisch); die Warteliste gibt es im Bild "event-driven" schon, neu sind in der Aufgabe die Nachrücker; "eigenes, auditierbares System" = Datenhoheit aus "eine Spalte, drei Services". Dazu die Folie "Vom Problem zum Stil" zeigen. -->

## Aufgabe 2: eine mögliche Lösung

```{.plantuml height=85%}
@startuml
skinparam defaultFontSize 15
skinparam ranksep 28
skinparam nodesep 18
actor "Studierende" as S
actor "Prüfungsamt" as PA
[API Gateway] as G
rectangle "Anmeldesystem: Modulith, Teams 1 bis 3" {
  [Kurskatalog] as K
  [Anmeldung + Warteliste] as A
  [Bewertungen] as B
  [Standorte] as T
}
database "PostgreSQL\nSchema je Modul" as DB
rectangle "Prüfungsdienst: Team 4" {
  [Prüfungen] as P
  database "Prüfungs-DB\nEvent Store, 10 Jahre" as PD
}
queue "Topic" as Q
rectangle "Konsumenten: Team 5" {
  [Benachrichtigung] as N
  [Export Prüfungsamt] as E
}
cloud "Mail-Dienst" as M
S --> G
PA --> G
G --> K
G --> A
G --> P
K --> DB
A --> DB
B --> DB
T --> DB
P --> PD
P -> A : Anmeldung prüfen (sync)
A ..> Q : Events (Outbox)
P ..> Q
Q ..> N
Q ..> E
N --> M
@enduml
```

## Aufgabe 2: die Entscheidungen dahinter

- Service-basiert mit drei Einheiten
- Der Modulith bleibt für Kurse, Anmeldung, Warteliste, Bewertungen
- Prüfungen als eigener Service mit eigener Datenbank: eigener Stakeholder, Audit, Historie, Release-Takt
- Benachrichtigung und Exporte als Event-Konsumenten: entkoppelt, am Stichtag unkritisch
- Eigenes Rechenzentrum: Deployment-Frage (Container, dieselben Artefakte), kein neuer Stil

# Zusammenfassung

## Zusammenfassung

- Ein Stil ist die Antwort auf vier Fragen: Schnitt, Deployment, Daten, Kommunikation
- Stile werden nach Qualitätsattributen bewertet
- Modular Monolith als Standardstart
- Jeder andere Stil antwortet auf ein konkretes Problem: vom Standard erst abweichen, wenn das Problem benannt ist
- Nicht notwendige Verteilung kostet mehr, als sie bringt
  - Unabhängigkeit kann für Komplexität sorgen
  - Entkopplung kann für Unübersichtlichkeit sorgen

## Nächste Vorlesung

- Betrieb, Observability & Deployment (Lukas)
