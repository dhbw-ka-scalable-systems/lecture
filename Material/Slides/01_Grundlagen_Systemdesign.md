---
title: "Skalierbare Systeme - Grundlagen Systemdesign"
topic: "scalable_systems_1_1"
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

# Organisatorisches

## Vorstellung: Silas Schnurr

- Per Du
- E-Mail-Adresse: [schnurr.silas@edu.dhbw-karlsruhe.de](mailto:schnurr.silas@edu.dhbw-karlsruhe.de)
- Seit 2025 IT-Berater/Lead Developer bei PTA IT-Beratung
- 2015 - 2025 bei PeakAvenue in Bühl
  - 2023 - 2025: Softwarearchitekt & Teamleiter Softwareentwicklung
  - 2021 - 2023: _M.Sc._ Informatik - HKA
  - 2018 - 2021: _B.Sc._ Informatik - DHBW Karlsruhe
  - 2015 - 2018: Ausbildung Fachinformatiker Anwendungsentwicklung

## Ablauf

- 7 Termine, insgesamt 26 Vorlesungseinheiten (VE)
  - Sechs Themenblöcke mit je 4 VE, im Wechsel von Silas und Lukas
  - Abschluss: Wiederholung & Klausurvorbereitung (2 VE)
- Freitags 8:30 bis 11:45 Uhr mit 15 Minuten Pause
  - Wöchentlich vom 02.10.2026 bis 06.11.2026
  - Termin 7 ein bis zwei Wochen vor der Klausur online (Klausurtermin?)
- Vorlesung mit durchgespielten Beispielen und Diskussion

## Material

- Vorlesungsfolien \rightarrow{} Slides
- Vorlesungsnotizen \rightarrow{} Notes
- Alles auf GitHub: [dhbw-ka-scalable-systems/lecture](https://github.com/dhbw-ka-scalable-systems/lecture)
  - Fertige PDFs unter Releases
  - Fehler in den Folien? \rightarrow{} PR
  - Auch verlinkt in Moodle

## Prüfungsleistung

- Klausur am Ende des Semesters
  - 50 % Verständnisfragen Multiple Choice (x aus n)
  - 50 % Anwendungsaufgaben: ein System entwerfen, Trade-offs begründen
- Details in der letzten Vorlesung (Klausurvorbereitung)
- Erlaubte Hilfsmittel: 1 handgeschriebenes DIN-A4-Blatt (2 Seiten) mit beliebigem Inhalt

## Erwartungen & Wünsche an die Vorlesung

## Ziele der Vorlesung

- Verstehen, wie aus „funktionierendem Code“ zuverlässige Systeme werden
- Ganzheitliche Betrachtung von Softwaresystemen
- Wie werden reale Systeme robust, sicher und skalierbar gestaltet?
- Nachvollziehen (und treffen) technischer Entscheidungen unter Berücksichtigung verschiedener Stakeholder und Umgebungen

## Vorlesungsinhalte

1. 02.10.2026 Grundlagen Systemdesign _(Silas)_
2. 09.10.2026 Datenarchitektur, Mandantenfähigkeit & Security _(Lukas)_
3. 16.10.2026 Technische Entscheidungsfindung: Trade-offs, Stakeholder & Kontext _(Silas)_
4. 23.10.2026 Resilienz, Fehlertoleranz & Hochverfügbarkeit _(Lukas)_
5. 30.10.2026 Architekturstile _(Silas)_
6. 06.11.2026 Betrieb, Observability & Deployment _(Lukas)_
7. Vor der Klausur: Wiederholung und Klausurvorbereitung _(2 VE, beide)_

## Literatur

- Mark Richards, Neal Ford: _Fundamentals of Software Architecture: An Engineering Approach_. O'Reilly, 2020
- Martin Fowler: _Patterns of Enterprise Application Architecture_. Addison-Wesley, 2013 (19. Druck)
- Neal Ford et al.: _Software Architecture: The Hard Parts: Modern Trade-off Analyses for Distributed Architectures_. O'Reilly, 2021

## Grundregeln

- Es gibt keine "richtige" Architektur, nur eine passende für einen Kontext
- Die Begründung von Entscheidungen ist wichtiger als die Entscheidung selbst
- Entscheidungen sind Kompromisse

# Skalierbare Systeme

## Definition System

Wikipedia:

> Als System wird etwas bezeichnet, dessen Struktur aus verschiedenen Komponenten mit unterschiedlichen Eigenschaften besteht, die aufgrund bestimmter geordneter und funktionaler Beziehungen untereinander als gemeinsames Ganzes betrachtet werden (können) und so von Anderem abgrenzbar sind.

## Definition Softwaresystem

Wikipedia:

> Ein Softwaresystem ist eine Verbindung von miteinander kommunizierenden Komponenten (Bausteinen) auf Softwarebasis, die das Zusammenwirken von Teilen eines Computersystems (eine Kombination aus Hardware und Software) ermöglichen.

## Definition Skalierbarkeit

Wikipedia:

> Unter Skalierbarkeit versteht man die Fähigkeit eines Systems, Netzwerks oder Prozesses zur Größenveränderung. Meist wird dabei die Fähigkeit des Systems zum Wachstum bezeichnet.

## Skalierbarkeit

- Ein System ist skalierbar, wenn es wachsende Last bewältigt, ohne dass Performance oder Kosten unverhältnismäßig leiden
- Keine Ja/Nein-Eigenschaft: "Wenn das System so wächst, welche Optionen haben wir?" (Kleppmann)
- Wachstum in mehreren Dimensionen
  - Last: Requests, gleichzeitige Nutzer
  - Daten: Volumen, Anzahl Datensätze
  - Geografie: Nutzer auf mehreren Kontinenten
  - Organisation: mehr Teams am selben System

## Abgrenzung

- Performance: Wie schnell ist das System bei gegebener Last?
- Elastizität: Wie schnell passt sich das System an schwankende Last an, auch nach unten?
- Effizienz: Wie viele Ressourcen (CPU, Speicher, Server, Geld) verbraucht eine Einheit Arbeit, z. B. ein Request?
  - Zwei gleich schnelle Systeme, eines braucht doppelt so viele Server \rightarrow{} gleiche Performance, halbe Effizienz
- Faustregel
  - Performance-Problem: schon für einen einzelnen Nutzer langsam
  - Skalierungsproblem: schnell für einen Nutzer, langsam unter Last

## Performance- oder Skalierungsproblem?

![](media/01_performance_vs_skalierung.pdf){height=88%}

## Last beschreiben

- Last wird durch Lastparameter beschrieben; welche das sind, hängt vom System ab
  - Webshop: Requests pro Sekunde, gleichzeitige Nutzer
  - Chat: offene Verbindungen, Nachrichten pro Sekunde
  - Reporting: Datenvolumen, Verhältnis von Lese- zu Schreibzugriffen
- Lastprofil: Wie verteilt sich die Last über die Zeit?
  - Tag/Nacht, Black Friday, Monatsabschluss, virale Ereignisse
- Ausgelegt wird auf die Spitze, nicht auf den Durchschnitt

## Lastprofil: Spitze statt Durchschnitt

![](media/01_lastprofil.pdf){height=88%}

## Performance messen

- Durchsatz: Wie viele Requests pro Sekunde schafft das System?
- Antwortzeit: Was der Client erlebt, vom Absenden bis zur Antwort
- Latenz: Wie lange ein Request wartet, bevor er bearbeitet wird (Netz, Queue)
- Antwortzeit ist keine Zahl, sondern eine Verteilung
- Perzentile statt Mittelwert
  - p50 (Median): Die Hälfte der Requests ist schneller
  - p99: 1 von 100 Requests ist langsamer

## Antwortzeit ist eine Verteilung

![](media/01_antwortzeit_verteilung.pdf){height=88%}

## Warum p99 zählt

- 99 % der Requests brauchen 80 ms, 1 % braucht 2 s \rightarrow{} Mittelwert rund 100 ms, sieht gut aus
- 1 % klingt wenig: Bei 1 Mio. Requests am Tag sind das 10.000 langsame
- Fan-out verstärkt Ausreißer: Ruft eine Seite 100 Backends auf, wartet sie in rund 63 % der Aufrufe auf mindestens einen p99-Ausreißer
- Langsame Requests kommen oft von den wichtigsten Kunden: viele Daten, viele Bestellungen

## Fan-out verstärkt Ausreißer

![](media/01_fanout.pdf){height=88%}

## Skalierbarkeit ist ein Qualitätsattribut von vielen

- Zuverlässigkeit, Wartbarkeit, Sicherheit, Kosten, Time-to-Market
- Skalierbarkeit kostet: Komplexität, Betrieb, Geld
- Vorzeitige Skalierung ist ein Fehler, fehlende Skalierungsoptionen auch
- Ziel der Vorlesung: bewusst entscheiden, nicht maximal skalieren

## Vertikal oder horizontal: Der Server ist zu klein

:::::: {.columns}
::: {.column width="50%"}
**Vertikal (scale up):** eine größere Maschine

```{.plantuml height=40%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
node "4 Kerne\n16 GB" as v1
node "\n16 Kerne\n64 GB\n" as v2 #FBE2C8
v1 -right-> v2 : aufrüsten
@enduml
```
:::
::: {.column width="50%"}
**Horizontal (scale out):** mehr Maschinen

```{.plantuml height=40%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
node "4 Kerne\n16 GB" as h0
node "4 Kerne\n16 GB" as h1 #FBE2C8
node "4 Kerne\n16 GB" as h2 #FBE2C8
node "4 Kerne\n16 GB" as h3 #FBE2C8
h0 -right[hidden]- h1
h0 -down[hidden]- h2
h1 -down[hidden]- h3
@enduml
```
:::
::::::

Gleiche Kapazität auf zwei Wegen. Rechts noch offen: Wer verteilt die Requests, und wo liegt der Zustand?

## Vertikal vs. horizontal skalieren

- Vertikale Skalierung (scale up): größere Maschine; einfach, begrenzt, teuer am oberen Ende
- Horizontale Skalierung (scale out): mehr Maschinen; nahezu unbegrenzt, erfordert Verteilung
- Shared-nothing-Architektur für Scale-out
- In der Praxis: Mischformen (On-Premises \leftrightarrow{} Cloud)

## Was teilen sich die Knoten?

:::::: {.columns}
::: {.column width="30%"}
**Shared Memory:** alles (scale up)

```{.plantuml height=46%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
skinparam nodesep 8
node "eine große Maschine" {
  rectangle "CPU" as c1
  rectangle "CPU" as c2
  rectangle "RAM" as r
  rectangle "Platte" as d
  c1 -right[hidden]- c2
  c1 -down[hidden]- r
  c2 -down[hidden]- d
}
@enduml
```
:::
::: {.column width="30%"}
**Shared Disk:** nur die Platte

```{.plantuml height=46%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
skinparam nodesep 14
node "CPU, RAM" as d1
node "CPU, RAM" as d2
database "gemeinsames\nSpeichersystem" as dd
d1 --> dd
d2 --> dd
@enduml
```
:::
::: {.column width="40%"}
**Shared Nothing:** nichts (scale out)

```{.plantuml height=30%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
node "CPU, RAM,\nPlatte" as n1 #FBE2C8
node "CPU, RAM,\nPlatte" as n2 #FBE2C8
n1 <-right-> n2 : nur\nNetzwerk
@enduml
```
:::
::::::

## Shared-nothing-Architektur

- Jeder Knoten hat eigene CPU, eigenen Speicher, eigene Platte
- Knoten teilen nichts und kommunizieren nur über das Netzwerk
- Gegenmodelle: Shared Memory (eine große Maschine), Shared Disk (mehrere Rechner an einem gemeinsamen Speichersystem)
- Vorteil: Knoten lassen sich unabhängig hinzufügen und entfernen, ein Ausfall bleibt lokal
- Nachteile: Daten müssen verteilt werden (Replikation, Partitionierung, Vertiefung in Vorlesung 2), das Netzwerk ist langsam und unzuverlässig (Vertiefung in Vorlesung 4)
- Für Anwendungsserver heißt das: zustandslos bauen, Zustand liegt woanders

## Skalierung früher und heute

- Früher: eigene Hardware, Beschaffung dauert Wochen bis Monate
  - Skalieren hieß meist: Server aufrüsten
- Cloud (AWS, Azure, GCP): neue Instanz in Minuten, Abrechnung nach Nutzung
  - Load Balancer, Datenbanken, Queues als Managed Service
  - Autoscaling und Container machen Scale-out zum Standard
- Aber: Auch vertikal geht heute weiter als früher, einzelne Instanzen mit Hunderten Kernen und TB RAM
- Scale-out ist billiger geworden, aber nicht kostenlos: Verteilung bringt Komplexität

## Schätzfrage: 100 Knoten

5 % der Arbeit lassen sich nicht parallelisieren. Wie viel schaffen 100 Knoten gegenüber einem?

- A: rund 95-mal so viel
- B: rund 50-mal so viel
- C: rund 17-mal so viel
- D: rund 2-mal so viel

<!-- Handzeichen, zwei Minuten. Auflösung auf den nächsten Folien: C nach Amdahl (100 / (1 + 0,05 · 99) = 16,8); D, sobald sich die Knoten zusätzlich abstimmen müssen (Chart zum Universal Scalability Law: 1,8 bei 100 Knoten). -->

## Grenzen der Skalierung

- Amdahlsches Gesetz: Der serielle Anteil begrenzt den Speedup
- Universal Scalability Law: Ab einer bestimmten Größe sinkt der Durchsatz durch mehr Knoten sogar
- Koordination ist der Feind: Locks, verteilte Transaktionen, Konsens
- Faustregel: Skalierung funktioniert gut, wo Arbeit unabhängig ist

## Amdahlsches Gesetz

![](./media/Amdahl.png){height=65%}

Von Frank Klemm, [_CC BY-SA 4.0_](https://creativecommons.org/licenses/by-sa/4.0/), [Wikimedia Commons](https://commons.wikimedia.org/w/index.php?curid=58073217)

## Universal Scalability Law (Gunther)

- Contention (Konkurrenz): Knoten warten auf eine gemeinsame Ressource
  - Auf der Baustelle: ein Kran für alle, mehr Arbeiter stehen sich im Weg
- Coherency (Kohärenz): Knoten müssen ihren Zustand untereinander abgleichen
  - Jeder mit jedem: Der Aufwand wächst quadratisch mit der Anzahl Knoten
  - Folge: Ab einem Punkt kostet jeder weitere Knoten mehr, als er bringt
- Alltag: Ein Team mit 30 Leuten kann langsamer als eines mit 10 sein

## Universal Scalability Law: mehr Knoten, weniger Durchsatz

![](media/01_usl.pdf){height=72%}

\rightarrow{} Schätzfrage: nach Amdahl C (16,8-fach), mit Abgleich der Knoten: D (1,8-fach)

## Zustand als Herausforderung

- Zustandslose Komponenten lassen sich beliebig replizieren
- Zustand muss irgendwo liegen: Datenbank, Cache, Session Store, Queue
- Shared nothing verschiebt das Problem nur: Der Zustandsspeicher wird zum geteilten Engpass
- Session-State-Muster nach Fowler: Client, Server und Database Session State
- Muster: Zustand nach außen verlagern, Zustand partitionieren

# Systemdesign als Methode

## Vorgehen (exemplarisch)

1. Anforderungen klären: funktional und nicht-funktional, Lastannahmen
2. Überschlagsrechnung: Last, Speicher, Bandbreite, Kosten
3. High-Level Design: Komponenten und Datenfluss
4. Vertiefung: Engpässe, Datenmodell, Skalierungspfade
5. Trade-offs benennen: Was haben wir bewusst nicht gemacht?

\rightarrow{} Kein Wasserfall: Erkenntnisse aus Schritt 4 ändern oft die Annahmen aus Schritt 1

## Latenzen, die man kennen sollte

| Operation                           | Dauer (Größenordnung) |
| ----------------------------------- | --------------------: |
| L1-Cache-Zugriff                    |                  1 ns |
| RAM-Zugriff                         |                100 ns |
| 1 MB sequenziell aus dem RAM lesen  |                  3 µs |
| Zufälliger Lesezugriff auf eine SSD |            10--100 µs |
| Roundtrip im selben Rechenzentrum   |                0,5 ms |
| Roundtrip Europa -- US-Westküste    |                150 ms |

Nach Jeff Dean und [Colin Scott](https://colin-scott.github.io/personal_website/research/interactive_latency.html), gerundet

## Latenzen im Maßstab

![](media/01_latenzen.pdf){height=74%}

\rightarrow{} Ein Netzwerkaufruf kostet so viel wie tausende Speicherzugriffe

## Faustregeln für die Überschlagsrechnung

- Ein Tag hat 86.400 Sekunden, zum Rechnen reichen 100.000
- 1 Mio. Nutzer mit 10 Aktionen pro Tag sind rund 116 Requests pro Sekunde
  - Spitze statt Durchschnitt: Faktor 2 bis 10 einplanen
- Speicher = Anzahl × Größe × Aufbewahrungsdauer
  - 1 Mio. Datensätze à 1 KB pro Tag sind rund 365 GB pro Jahr
- Kosten: Preisrechner der Cloud-Anbieter (AWS, Azure, GCP)
- Verfügbarkeit: 99 % sind 3,65 Tage Ausfall pro Jahr, 99,9 % noch 8,8 Stunden (Vertiefung in Vorlesung 4)

## Vom Design zum Code

- Viele Entscheidungen müssen vor der ersten Zeile Code fallen
  - Kommunikation: REST, gRPC, asynchron über Queues?
  - API-Vorgaben: Limits, Paging, grundsätzlicher Aufbau der Payloads
- Manche Technologien sind gesetzt (Firma, Kunde, Betrieb), andere offen
- Was das Design voraussetzt, muss im Code eingehalten werden: zustandslos, idempotent, Paging statt "alles laden"
- Das muss vorgegeben und geprüft werden: Konventionen, Reviews, Tests, Linter
- Mit KI-Agenten noch wichtiger: Sie kennen nur, was im Kontext steht

# Systemdesign-Bausteine

## Wozu dieser Überblick?

- Werkzeugkasten für den Rest der Vorlesung
- Jeder Baustein löst ein Problem und bringt neue mit
- Viele Themen werden heute nur angerissen und später vertieft
- Bis zur nächsten Vorlesung: die Bausteine passiv kennen
  - Tipp: direkt auf das A4-Blatt für die Klausur schreiben
- Empfehlung zum Wiederholen: NeetCode, [_20 System Design Concepts Explained in 10 Minutes_](https://www.youtube.com/watch?v=i53Gi_K3o7I)

## Systemdesign, Softwarearchitektur, Softwaredesign

- Systemdesign: Welche Bausteine (Server, Datenbanken, Caches, Queues) arbeiten zur Laufzeit wie zusammen?
- Softwarearchitektur: grundlegende Struktur, Stile, Schnitt in Komponenten, Entscheidungen und ihre Begründung (Grundlagen dazu in Vorlesung 3 und 5)
- Softwaredesign: Klassen, Schnittstellen und Muster im Code, beschrieben z. B. mit UML
- Die Grenzen sind fließend
- Gemeinsam: Qualitätsattribute wie Skalierbarkeit entstehen auf allen drei Ebenen

## Hinweis zu den folgenden Folien

- Die Übersicht ist bewusst nicht vollständig
  - nicht alle Bausteine, nicht alle Einsatzzwecke, nicht alle Vor- und Nachteile, nicht alle Alternativen
- Hilfe, um zu verstehen, welches Problem ein Baustein löst und welches er neu schafft

## Durchgängiges Beispiel: ein Webshop

```{.plantuml height=22%}
@startuml
skinparam defaultFontSize 18
skinparam shadowing false
left to right direction
skinparam ranksep 60
actor "Kunden" as K
[Shop-Server\nKatalog, Warenkorb, Bestellung] as S
database "Datenbank" as DB
K --> S : HTTPS
S --> DB
@enduml
```

- Ausgangslage: ein Server und eine Datenbank, das reicht für die ersten Kunden
- Der Shop wächst: Bildfolien zeigen ein Problem des Shops und den Baustein dagegen
- Am Ende steht eine Landkarte, die die Bausteine im Webshop zusammensetzt

# Systemdesign: Grundlagen & Skalierung

## Load Balancer: Ein Server reicht nicht mehr

:::::: {.columns}
::: {.column width="28%"}
**Vorher:** ein Server

```{.plantuml height=58%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
skinparam ranksep 30
actor "Kunden" as K
[Shop-Server\nEngpass und\nSingle Point\nof Failure] as S #F3D3D3
database "Datenbank" as DB
K --> S
S --> DB
@enduml
```
:::
::: {.column width="72%"}
**Nachher:** Load Balancer vor drei Instanzen

```{.plantuml height=58%}
@startuml
skinparam defaultFontSize 22
skinparam shadowing false
left to right direction
skinparam ranksep 16
skinparam nodesep 16
actor "Kunden" as K
[Load\nBalancer] as LB #FBE2C8
[Shop 1] as S1
[Shop 2] as S2
[Shop 3\nHealth Check\nschlägt fehl] as S3 #F3D3D3
database "Daten-\nbank" as DB
K --> LB
LB --> S1
LB --> S2
LB ..> S3 : aus der\nRotation
S1 --> DB
S2 --> DB
@enduml
```
:::
::::::

Black Friday mit Load Balancer: Welcher Kasten ist jetzt Engpass oder Single Point of Failure?

<!-- Erwartung: die Datenbank (alle Instanzen hängen an ihr) und der Load Balancer selbst. Der Load Balancer steht als Nachteil auf der nächsten Folie, die Datenbank als geteilter Engpass auf "Zustand als Herausforderung". -->

## Load Balancer

- **Problem:** Eine einzelne Instanz ist Engpass für die Last und Single Point of Failure
- **Lösung:** verteilt eingehende Anfragen auf mehrere Instanzen und nimmt defekte per Health Check aus der Rotation
- **Nachteile:** zusätzlicher Hop, selbst ein Single Point of Failure und muss redundant sein (Vertiefung in Vorlesung 4)
- **Alternativen:** Verteilung über DNS, clientseitiges Load Balancing über Service Discovery
- **Beispiele:** nginx, HAProxy, AWS ELB, Azure Load Balancer

<!-- Bei Nachfrage: Layer 4 (TCP, schnell, sieht keine Inhalte) vs. Layer 7 (HTTP, Routing nach Pfad, Header, Cookie). Algorithmen: Round Robin, Least Connections, gewichtet, Hash auf Client oder Schlüssel. -->

## CDN: Die Kundin sitzt weit weg

```{.plantuml height=58%}
@startuml
skinparam defaultFontSize 22
skinparam shadowing false
left to right direction
skinparam ranksep 16
skinparam nodesep 70
actor "Kundin an der\nUS-Westküste" as K
node "CDN-Edge\nUS-Westküste" as E #FBE2C8
node "Origin:\nShop-Server\nin Europa" as O
K --> E : Bilder, JavaScript:\nwenige ms je Roundtrip
E ..> O : nur, wenn die Edge\ndie Datei noch nicht hat
K --> O : Seite, Warenkorb, Bestellung:\n150 ms je Roundtrip
@enduml
```

Ohne CDN geht jedes Produktbild über den Atlantik. Mit CDN nur noch die Seite selbst, Warenkorb und Bestellung.

## Content Delivery Network (CDN)

- **Problem:** Nutzer weit weg vom Server warten lange, und jeder Abruf belastet den Ursprungsserver
- **Lösung:** verteilte Cache-Server nah am Nutzer (Edge), die statt des Ursprungsservers (Origin) ausliefern, vor allem Bilder, JavaScript und Videos
- Fängt nebenbei DDoS-Angriffe ab
- Heute auch API-Antworten an der Edge cachen und Code dort ausführen (Edge Functions)
- **Nachteile:** Invalidierung über viele Standorte, Kosten nach Traffic, Abhängigkeit vom Anbieter
- **Alternativen:** eigener Reverse-Proxy-Cache, Server in mehreren Regionen
- **Beispiele:** Cloudflare, Akamai, AWS CloudFront, Azure Front Door

## Caching: dieselbe Produktseite, immer wieder

:::::: {.columns}
::: {.column width="52%"}
**Erster Aufruf: Miss**

```{.plantuml height=56%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
hide footbox
participant "Shop" as S
participant "Cache" as C #FBE2C8
database "Datenbank" as DB
S -> C : Produkt 42?
C --> S : nicht vorhanden
S -> DB : teure Abfrage
DB --> S : Produkt 42
S -> C : Produkt 42 ablegen
@enduml
```
:::
::: {.column width="48%"}
**Weitere Aufrufe: Hit, bis der Eintrag abläuft**

```{.plantuml height=34%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
hide footbox
participant "Shop" as S
participant "Cache" as C #FBE2C8
database "Datenbank" as DB
S -> C : Produkt 42?
C --> S : Produkt 42
@enduml
```
:::
::::::

Ohne Cache fragt jeder von tausenden Aufrufen die Datenbank. Mit Cache nur der erste, dafür kann die Kopie veraltet sein.

## Caching

- **Problem:** Dieselben Daten werden immer wieder teuer berechnet oder geladen, z. B. Produktseiten oder Ergebnisse von Abfragen
- **Lösung:** Kopie von Daten an einem schnelleren oder näheren Ort; lohnt sich für Daten, die oft gelesen und selten geändert werden
- **Ebenen:** Browser, CDN / Reverse Proxy, Anwendung (In-Memory oder Redis), Datenbank
- **Kennzahl:** Trefferquote (Hit Rate)
- **Nachteile:** Daten können veraltet sein, zusätzlicher Speicher und Betrieb, Fehler schwer nachzuvollziehen
- **Alternativen:** schnellere Abfrage (Index), Read Replicas, Ergebnisse vorberechnen
- **Beispiele:** Redis, Memcached

## Aufgabe: Die Produktseite ist langsam

**Arbeitszeit: 5 Minuten — 2 allein, 3 zu zweit**

Die Produktseite lädt für einen einzelnen Nutzer in 200 ms, am Black Friday in 4 s. Gemessen am Black Friday: Shop-Server bei 30 % CPU, 3,5 der 4 s wartet er auf die Datenbank.

1. Performance- oder Skalierungsproblem?
2. Das Team will drei weitere Shop-Server hinter den Load Balancer stellen. Hilft das?
3. Welcher Baustein hilft, und welches Problem bringt er neu mit?

Ergebnis: ein Baustein mit Begründung

## Besprechung: Die Produktseite ist langsam

- Skalierungsproblem: schnell für einen Nutzer, langsam unter Last
- Mehr Shop-Server helfen nicht: Die Server warten, der Engpass ist die Datenbank
- CDN: nimmt Bilder und Skripte vom Server; die 3,5 s bleiben, solange die Seite selbst nicht an der Edge gecacht wird
- Cache: spart die wiederholte Abfrage der Produktdaten, liefert aber womöglich veraltete Preise
- Auch vertretbar: schnellere Abfrage (Index) oder Read Replicas, zwei Alternativen von der Caching-Folie
- Erst messen, dann bauen: Ohne die Messung hätte das Team drei Server gekauft

<!-- Mündlich: Was hättet ihr gemessen, wenn es die Zahlen nicht gäbe? Antwortzeit je Schritt (Server, Datenbank, Netz), Auslastung, Trefferquote. -->

# Systemdesign: Kommunikation

## IP, TCP und UDP (Wiederholung)

- IP: adressiert Rechner und transportiert Pakete, ohne Garantie
- TCP: Verbindung mit garantierter, geordneter Zustellung
  - Nachteile: Verbindungsaufbau kostet einen Roundtrip, ein verlorenes Paket hält alle folgenden auf
- UDP: ohne Verbindung und Garantie, dafür schnell: Video, Spiele, DNS, HTTP/3
- Für das Systemdesign: Verbindungen wiederverwenden (Keep-Alive, Connection Pooling)

## DNS: vom Namen zur Adresse (Wiederholung)

```{.plantuml height=66%}
@startuml
skinparam defaultFontSize 18
skinparam shadowing false
hide footbox
participant "Browser" as B
participant "Resolver\ndes Providers" as R #FBE2C8
participant "Root- und\nTLD-Server" as T #FBE2C8
participant "Nameserver von\nshop.example" as N #FBE2C8
participant "Shop\n203.0.113.10" as S
B -> R : shop.example?
R -> T : wer ist zuständig?
T --> R : Nameserver von shop.example
R -> N : shop.example?
N --> R : 203.0.113.10, TTL 300 s
R --> B : 203.0.113.10
B -> S : HTTPS
@enduml
```

Der Resolver merkt sich die Antwort bis zu 300 Sekunden: Zieht der Shop um, landen Kunden so lange bei der alten Adresse.

## Domain Name System (DNS)

- **Problem:** Menschen und Programme brauchen stabile Namen, IP-Adressen ändern sich
- **Lösung:** übersetzt Namen in IP-Adressen, hierarchisch und verteilt
- **Einsatz im Systemdesign:** einfache Lastverteilung über mehrere Adressen, Failover, Nutzer zur nächsten Region leiten (GeoDNS)
- **Nachteile:** Antworten werden nach TTL gecacht, Änderungen wirken verzögert, Clients halten sich nicht immer an die TTL
- DNS ist eine kritische Abhängigkeit: Der Ausfall von Dyn 2016 legte Twitter, GitHub und Netflix lahm
- **Alternativen:** Anycast, Service Discovery innerhalb des Rechenzentrums

## HTTP (Wiederholung)

- Request/Response und zustandslos: Grundlage für horizontale Skalierung
- Methoden mit Semantik: GET ist sicher; GET, PUT und DELETE sind idempotent, POST nicht (Bezug Vorlesung 4)
- Caching ist eingebaut: `Cache-Control`, `ETag`; CDN und Proxys cachen mit
- Statuscodes als Vertrag: `429 Too Many Requests`, `503 Service Unavailable`, `Retry-After`
- Versionen: HTTP/1.1, HTTP/2 (mehrere Anfragen über eine Verbindung), HTTP/3 (QUIC über UDP)

## TLS / HTTPS & Data-in-Transit Encryption

- **Problem:** Unterwegs im Netz kann mitgelesen und verändert werden
- **Lösung:** verschlüsselt die Verbindung und weist die Identität des Servers über Zertifikate nach; Standard für jede Verbindung nach außen
- **Nachteile:** Handshake kostet Roundtrips und CPU (mit TLS 1.3 gering), Zertifikate verwalten und erneuern
- Wo endet TLS? Am Load Balancer (TLS Termination) oder erst im Service (Ende-zu-Ende, mTLS zwischen Services)
- Vertiefung in Vorlesung 2

# Systemdesign: APIs & Service-Architektur

## REST

- **Problem:** Clients und Server verschiedener Teams und Firmen müssen einheitlich miteinander reden
- **Lösung:** Ressourcen über URLs, Standardmethoden von HTTP, zustandslos; Standard für öffentliche APIs und Web-Backends
- **Vorteile:** einfach, überall unterstützt, HTTP-Caching nutzbar
- **Nachteile:** Over- und Underfetching, viele Requests für eine Ansicht, Schema nur optional (OpenAPI)
- Vorab festlegen: Paging, Versionierung, Fehlerformat, Limits
- **Alternativen:** GraphQL, gRPC

## GraphQL: eine Ansicht, viele Requests

Die Produktansicht der App braucht Name, Preis, Bewertungen und deren Autoren

:::::: {.columns}
::: {.column width="50%"}
**REST:** mehrere Requests, ganze Objekte

```
GET /produkte/42
    alle Felder: Overfetching
GET /produkte/42/bewertungen
    ohne Autoren: Underfetching
GET /nutzer/7
    je Autor ein weiterer Request
```
:::
::: {.column width="50%"}
**GraphQL:** eine Query, nur diese Felder

```graphql
query {
  produkt(id: 42) {
    name preis
    bewertungen {
      text autor { name }
    }
  }
}
```
:::
::::::

<!-- Das N+1 verschwindet nicht, es wandert vom Client in den Server (Nachteil auf der nächsten Folie). -->

## GraphQL

- **Problem:** Verschiedene Clients (Web, App) brauchen verschiedene, oft verschachtelte Daten; eine feste API liefert zu viel oder zu wenig
- **Lösung:** Client beschreibt in einer Query genau die Daten, die er braucht; ein Endpunkt
- **Vorteile:** kein Over- und Underfetching, typisiertes Schema
- **Nachteile:** HTTP-Caching kaum nutzbar, teure Queries möglich und müssen begrenzt werden, N+1-Abfragen im Server
- **Alternativen:** REST mit einem Backend for Frontend, gRPC

## gRPC: ein Vertrag für interne Aufrufe

```{.plantuml height=54%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
skinparam ranksep 40
skinparam nodesep 150
file "zahlung.proto\nService und Nachrichten" as P #FBE2C8
[Bestellung\nClient-Code generiert] as C
[Zahlung\nServer-Gerüst generiert] as Z
P ..> C : Code-Generierung
P ..> Z : Code-Generierung
C -right-> Z : HTTP/2, binär\n(Protocol Buffers)
@enduml
```

Der Shop ist inzwischen in Services geteilt. Entfernt das Zahlungs-Team ein Feld oder benennt es um, scheitert der Build der Bestellung, nicht erst der Kauf.

## gRPC

- **Problem:** Interne Services rufen sich millionenfach auf, JSON als Text ist groß, langsam und ohne festen Vertrag
- **Lösung:** Remote Procedure Calls über HTTP/2 mit Protocol Buffers (binär, mit Schema), auch als Stream
- **Vorteile:** kompakt und schnell, Code-Generierung aus dem Schema, typsicher
- **Nachteile:** im Browser nur über Umweg (gRPC-Web), Nachrichten nicht direkt lesbar
- **Alternativen:** REST mit JSON, Messaging

## WebSockets: Wo ist meine Bestellung?

:::::: {.columns}
::: {.column width="50%"}
**Polling:** Die App fragt immer wieder

```{.plantuml height=62%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
hide footbox
participant "App" as A
participant "Shop" as S
A -> S : Status der Bestellung?
S --> A : unverändert
A -> S : Status der Bestellung?
S --> A : unverändert
A -> S : Status der Bestellung?
S --> A : versendet
@enduml
```
:::
::: {.column width="50%"}
**WebSocket:** offen, beide Seiten senden

```{.plantuml height=48%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
hide footbox
participant "App" as A
participant "Shop" as S #FBE2C8
A -> S : Verbindung öffnen
S -> A : bezahlt
A -> S : Lieferadresse ändern
S -> A : versendet
@enduml
```
:::
::::::

<!-- Frage in die Runde: Braucht die reine Statusanzeige beide Richtungen? Nein, dafür reichen Server-Sent Events (Alternative auf der nächsten Folie). -->

## WebSockets

- **Problem:** Chat, Live-Updates oder Spiele brauchen Nachrichten vom Server, bei HTTP fragt aber nur der Client
- **Lösung:** dauerhafte, bidirektionale Verbindung zwischen Client und Server
- **Nachteile:** Jede Verbindung ist Zustand auf einem Server \rightarrow{} Load Balancing und Scale-out schwieriger
- Verbindungsabbrüche und Wiederverbinden müssen behandelt werden
- **Alternativen:** Polling, Long Polling, Server-Sent Events (nur Server zu Client)

## API Gateway: drei Clients, drei Services

:::::: {.columns}
::: {.column width="50%"}
**Vorher:** Jeder Service macht Authentifizierung und Limits selbst

```{.plantuml height=50%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
skinparam ranksep 60
skinparam nodesep 20
actor "Browser" as b
actor "App" as a
actor "Partner" as p
[Katalog\nAuth, Limits] as k
[Warenkorb\nAuth, Limits] as w
[Bestellung\nAuth, Limits] as o
b --> k
b --> w
b --> o
a --> k
a --> w
a --> o
p --> k
p --> o
@enduml
```
:::
::: {.column width="50%"}
**Nachher:** eine Adresse, Querschnittsthemen an einer Stelle

```{.plantuml height=56%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
skinparam ranksep 26
skinparam nodesep 30
actor "Browser" as b
actor "App" as a
actor "Partner" as p
[API Gateway\nTLS, Authentifizierung,\nRate Limiting, Routing] as GW #FBE2C8
[Katalog] as k
[Warenkorb] as w
[Bestellung] as o
b --> GW
a --> GW
p --> GW
GW --> k
GW --> w
GW --> o
@enduml
```
:::
::::::

## API Gateway & Reverse Proxy

- **Problem:** Jeder Service müsste TLS, Authentifizierung und Limits selbst umsetzen, und Clients müssten alle Adressen kennen
- Reverse Proxy: steht vor den Servern und leitet Anfragen weiter; TLS, Caching, Kompression
- API Gateway: Reverse Proxy mit API-Funktionen: Authentifizierung, Rate Limiting, Routing auf Services
- **Nachteile:** zusätzlicher Hop, zentraler Engpass, Gefahr, dass Fachlogik ins Gateway wandert
- **Alternativen:** Querschnittsthemen in jedem Service (Bibliothek), Service Mesh
- **Beispiele:** nginx, Kong, AWS API Gateway, Azure API Management

## Rate Limiting: Ein Client überlastet alle

![](media/01_rate_limit.pdf){height=70%}

Partner-Import in einer Retry-Schleife: Ohne Limit fehlt diese Kapazität allen anderen

## Rate Limiting & Throttling

- **Problem:** Ein einzelner Client, ob fehlerhaft oder böswillig, kann das System für alle überlasten
- **Lösung:** begrenzt Anfragen pro Client und Zeitfenster, Antwort `429 Too Many Requests`
- **Einsatz:** öffentliche APIs, Login gegen das Erraten von Passwörtern, faire Verteilung zwischen Mandanten (Bezug Vorlesung 2)
- Throttling: Anfragen verlangsamen oder einreihen statt ablehnen
- **Nachteile:** Zähler muss über alle Instanzen geteilt werden (z. B. Redis), legitime Spitzen werden abgelehnt
- Vertiefung in Vorlesung 4

<!-- Bei Nachfrage: Algorithmen Fixed Window, Sliding Window, Token Bucket. -->

## Monolith vs. Microservices: Was wird kopiert?

:::::: {.columns}
::: {.column width="50%"}
**Monolith:** Der ganze Shop wird kopiert

```{.plantuml height=54%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
left to right direction
skinparam ranksep 40
skinparam nodesep 12
[Katalog, Warenkorb,\nBestellung] as m1 #FBE2C8
[Katalog, Warenkorb,\nBestellung] as m2 #FBE2C8
[Katalog, Warenkorb,\nBestellung] as m3 #FBE2C8
database "eine\nDatenbank" as d
m1 --> d
m2 --> d
m3 --> d
@enduml
```
:::
::: {.column width="50%"}
**Microservices:** Nur der Katalog wird kopiert

```{.plantuml height=54%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
left to right direction
skinparam ranksep 40
skinparam nodesep 8
[Katalog] as k1 #FBE2C8
[Katalog] as k2 #FBE2C8
[Katalog] as k3 #FBE2C8
[Warenkorb] as w
[Bestellung] as o
database "Katalog-DB" as dk
database "Warenkorb-DB" as dw
database "Bestell-DB" as do
k1 --> dk
k2 --> dk
k3 --> dk
w --> dw
o --> do
@enduml
```
:::
::::::

Black Friday: Der Katalog hat zehnmal so viele Aufrufe wie die Bestellung. Was kostet die rechte Seite?

<!-- Erwartung: drei Datenbanken, Aufrufe über das Netz, keine gemeinsame Transaktion, mehr Betrieb. Das ist der Preis auf der nächsten Folie ("ein verteiltes System mit allen Kosten"). -->

## Monolith vs. Microservices

- Monolith: eine deploybare Einheit, meist eine Datenbank
  - einfach zu entwickeln, testen und betreiben; skaliert nur als Ganzes
- Microservices: viele kleine, unabhängig deploybare Services mit eigenen Daten
  - einzeln skalierbar und deploybar, aber ein verteiltes System mit allen Kosten
- Dazwischen: modularer Monolith (Modulith), service-basierte Architektur
- Faustregel: Monolith, wenn möglich; aufteilen, wenn nötig
- Vertiefung in Vorlesung 5

## Aufgabe: Welche API für wen?

**Arbeitszeit: 5 Minuten — 2 allein, 3 zu zweit**

Der Webshop hat vier Zugriffswege:

- Browser und App zeigen dieselben Produkte in verschiedenen Ansichten
- Partner: Fremde Firmen rufen Bestellungen automatisiert ab
- Intern: Der Warenkorb fragt den Katalog bei jedem Aufruf nach den Preisen
- App: zeigt den Status der Bestellung live an

1. Welche API-Form wählt ihr je Zugriffsweg, und welchen Nachteil nehmt ihr in Kauf?
2. Welche Zugriffswege laufen über das API Gateway, und was übernimmt es dort?

## Besprechung: Welche API für wen?

\footnotesize

| Zugriffsweg  | Wahl       | Grund                            | Nachteil                   |
| :----------- | :--------- | :------------------------------- | :------------------------- |
| Browser, App | GraphQL    | Ansicht holt genau ihre Felder   | HTTP-Caching kaum nutzbar  |
| Partner      | REST       | einfach, überall unterstützt     | Over- und Underfetching    |
| Intern       | gRPC       | kompakt, schnell, fester Vertrag | nicht direkt lesbar        |
| Status live  | WebSockets | Server meldet sich selbst        | Verbindung ist Zustand     |

\normalsize

- Auch vertretbar: REST mit Backend for Frontend statt GraphQL, Server-Sent Events statt WebSockets
- API Gateway: TLS, Authentifizierung, Rate Limiting je Partner, Routing; der interne Aufruf läuft nicht darüber

<!--
# Systemdesign: Persistenz

## SQL

- **Problem:** Strukturierte Daten mit Beziehungen sollen dauerhaft, konsistent und flexibel abfragbar gespeichert werden
- **Lösung:** relationale Datenbank: Tabellen mit festem Schema, Beziehungen über Schlüssel, Abfragen mit SQL
- **Vorteile:** ACID, ausgereift, Joins, Constraints sichern Konsistenz
- **Nachteile:** Schemaänderungen aufwendig, Schreiblast schwer über eine Maschine hinaus zu skalieren
- **Beispiele:** PostgreSQL, MySQL, SQL Server, Oracle
- die Standardwahl, solange nichts dagegen spricht (Mehr in Vorlesung 2)

## ACID

- **A**tomicity: ganz oder gar nicht
- **C**onsistency: Constraints und Invarianten bleiben gültig
- **I**solation: parallele Transaktionen stören sich nicht, je nach Isolationslevel
- **D**urability: bestätigt heißt gespeichert, auch nach einem Absturz
- **Nachteile:** Koordination und Locks (Bezug Universal Scalability Law)
- Über mehrere Knoten deutlich teurer (Vertiefung in Vorlesung 2)

## NoSQL

- **Problem:** Manche Daten passen schlecht in Tabellen, oder die Last übersteigt, was eine relationale Datenbank schafft
- Sammelbegriff für nicht-relationale Datenbanken (Vertiefung in Vorlesung 2)
- **Vorteile:** oft für Scale-out gebaut, flexibles Schema
- **Nachteile:** weniger Abfragemöglichkeiten, Joins und Transaktionen eingeschränkt, Datenmodell folgt den Zugriffen

## Object / Blob Storage

- **Problem:** Große Dateien wie Bilder, Videos, Backups oder Logs gehören weder in die Datenbank noch auf die Platte eines einzelnen Servers
- **Lösung:** Dateien als Objekte mit Schlüssel und Metadaten, Zugriff über eine HTTP-API
- **Vorteile:** praktisch unbegrenzt, günstig, hoch verfügbar
- **Nachteile:** keine Abfragen, keine Teiländerungen, höhere Latenz als ein lokales Dateisystem
- Muster: Datei in den Object Storage, Verweis in die Datenbank, Auslieferung über CDN oder signierte URLs
- **Alternativen:** Netzwerk-Dateisystem, Blobs in der Datenbank (selten sinnvoll)
- **Beispiele:** AWS S3, Azure Blob Storage, MinIO

## Search Engines

- **Beispielproblem:** Eine Produktsuche mit `LIKE '%...%'` in der Datenbank ist langsam und findet weder Tippfehler noch ähnliche Bedeutungen
- Suchmaschine: invertierter Index für Volltextsuche, Relevanz, Facetten, Tippfehlertoleranz
- **Nachteile:** zweite Datenhaltung, der Index hinkt hinterher, eigener Betrieb
- **Alternativen:** Volltextsuche in PostgreSQL oder SQL Server
- **Beispiele:** Elasticsearch, OpenSearch, Solr
-->

# Systemdesign: Asynchrone Kommunikation & Datenverarbeitung

## Synchron vs. asynchron: Wer wartet auf die Mail?

:::::: {.columns}
::: {.column width="44%"}
**Synchron:** warten auf die Mail

```{.plantuml height=50%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
hide footbox
actor "Kundin" as K
participant "Bestellung" as B
participant "Mail-Dienst" as M
K -> B : bestellen
B -> M : Mail senden
M --> B : gesendet
B --> K : angenommen
@enduml
```
:::
::: {.column width="56%"}
**Asynchron:** Antwort sofort, Mail später

```{.plantuml height=50%}
@startuml
skinparam defaultFontSize 20
skinparam shadowing false
hide footbox
actor "Kundin" as K
participant "Bestellung" as B
queue "Queue" as Q #FBE2C8
participant "Mail-Dienst" as M
K -> B : bestellen
B ->> Q : Mail-Auftrag
B --> K : angenommen
Q ->> M : später
@enduml
```
:::
::::::

Was passiert jeweils, wenn der Mail-Dienst ausfällt?

<!-- Erwartung: Links hängt oder scheitert die Bestellung mit, rechts wartet der Auftrag in der Queue, die Bestellung geht durch. Das ist die zeitliche Kopplung der nächsten Folie. -->

## Synchron vs. asynchron

- Synchron: Der Aufrufer wartet auf die Antwort (HTTP, gRPC)
  - einfach zu verstehen, aber zeitlich gekoppelt: Ist der Aufgerufene langsam oder weg, leidet der Aufrufer mit
- Asynchron: Der Aufrufer legt eine Nachricht ab und arbeitet weiter
  - zeitlich entkoppelt, aber das Ergebnis kommt später, Fehler sind schwerer nachzuvollziehen
- Faustregel: synchron, wenn die Antwort sofort gebraucht wird, sonst asynchron
- Kopplung und Kohäsion allgemein: Vertiefung in Vorlesung 5

## Message Queues: die Lastspitze abfedern

![](media/01_queue_lastspitze.pdf){height=88%}

<!-- Und wenn die Spitze nicht endet? Dann läuft die Queue voll: Überleitung zu Backpressure auf der nächsten Folie. -->

## Message Queues

- **Problem:** Langsame Arbeit im Request (E-Mails, Bildverarbeitung) lässt den Nutzer warten, und Lastspitzen treffen das System ungebremst
- **Lösung:** Puffer zwischen Produzent und Konsument, jede Nachricht verarbeitet genau ein Worker; beide Seiten skalieren unabhängig
- Backpressure: Was passiert, wenn Produzenten schneller sind als Konsumenten?
- Zustellung meist at-least-once \rightarrow{} Konsumenten müssen idempotent sein
- **Nachteile:** Eventual Consistency (Vertiefung in Vorlesung 2), schwerer nachzuvollziehen, Umgang mit fehlerhaften Nachrichten (Dead Letter Queue)
- **Beispiele:** RabbitMQ, AWS SQS, Azure Service Bus

## Event Streaming: Die Betrugserkennung kommt später dazu

![](media/01_queue_vs_log.pdf){height=88%}

## Event Streaming (Kafka vs. Queues)

- **Problem:** Aus einer Queue ist eine Nachricht nach der Verarbeitung weg, neue Konsumenten und Korrekturen brauchen aber die Historie
- Queue: Nachricht wird nach der Verarbeitung gelöscht
- Log: Ereignisse werden dauerhaft und geordnet gespeichert, jeder Konsument merkt sich seine Position (Offset)
- Damit möglich: Ereignisse erneut abspielen, viele unabhängige Konsumenten, Reihenfolge pro Partition
- **Einsatz:** Datenpipelines, Event Sourcing, Integration vieler Systeme, Analytics
- **Nachteile:** aufwendiger Betrieb, Partitionierung planen, Reihenfolge nur innerhalb einer Partition
- **Beispiele:** Apache Kafka, AWS Kinesis, Azure Event Hubs

## Batch vs. Stream: sofort oder über Nacht?

```{.plantuml height=60%}
@startuml
skinparam defaultFontSize 22
skinparam shadowing false
left to right direction
skinparam ranksep 60
skinparam nodesep 40
queue "Event Stream\nBestell-Ereignisse" as ES
[Betrugserkennung\nStream: Ergebnis\nin Sekunden] as F #FBE2C8
[Abrechnung, Reports\nBatch: Ergebnis\nnach Stunden] as BA #FBE2C8
ES ..> F : jedes Ereignis\nsofort
ES ..> BA : nachts alle\nEreignisse auf einmal
@enduml
```

Dieselben Bestell-Ereignisse, zwei Arten der Verarbeitung

## Batch vs. Stream Processing

- Batch: große Datenmenge auf einmal verarbeiten, z. B. nächtlich
  - einfach, effizient, wiederholbar, aber Ergebnisse erst nach Stunden
- Stream: jedes Ereignis verarbeiten, sobald es eintrifft
  - Ergebnisse in Sekunden, aber komplex: verspätete und doppelte Ereignisse, Zustand
- **Beispiele:** Abrechnung und Reports (Batch) vs. Betrugserkennung und Live-Dashboards (Stream)
- **Werkzeuge:** Spark (Batch), Flink und Kafka Streams (Stream)

## Aufgabe: Bestellung abschließen

**Arbeitszeit: 5 Minuten — 2 allein, 3 zu zweit**

Nach dem Klick auf "Kaufen": Zahlung prüfen, Lagerbestand reservieren, Bestätigungsmail senden, Rechnung als PDF erzeugen, Betrugserkennung, Umsatzreport

1. Ordnet jeden Schritt zu: synchron im Request, Queue oder Event Stream
2. Was sieht die Kundin, während der Rest noch läuft?

Ergebnis: Tabelle mit Schritt, Zuordnung und Grund

## Besprechung: Bestellung abschließen

\footnotesize

| Schritt                                  | Zuordnung      | Grund                                     |
| :--------------------------------------- | :------------- | :---------------------------------------- |
| Zahlung prüfen, Lagerbestand reservieren | synchron       | die Antwort hängt davon ab                |
| Bestätigungsmail, Rechnung als PDF       | Queue          | langsam; ein Worker je Auftrag genügt     |
| Betrugserkennung, Umsatzreport           | Event Stream   | mehrere unabhängige Konsumenten, Historie |

\normalsize

- Die Kundin sieht sofort "Bestellung angenommen", den Status danach live in der App
- Betrugserkennung synchron ist vertretbar, wenn sie die Annahme blockieren soll: Risiko gegen Latenz

<!-- Drei Minuten, danach die Landkarte: Sie zeigt dieselbe Zuordnung im Bild. -->

## Landkarte: die Bausteine im Webshop

```{.plantuml height=68%}
@startuml
skinparam defaultFontSize 24
skinparam shadowing false
left to right direction
skinparam ranksep 14
skinparam nodesep 6
actor "Browser\nGraphQL" as web
actor "App\nGraphQL,\nWebSocket" as app
actor "Partner\nREST" as partner
cloud "DNS" as dns
cloud "CDN" as cdn
[API Gateway\nTLS, Auth,\nRate Limit] as gw
[Load\nBalancer] as lb
collections "Katalog\nmehrere\nInstanzen" as kat
database "Cache" as cache
database "Katalog-DB" as kdb
[Warenkorb] as cart
[Bestellung] as order
database "Bestell-DB" as odb
[Zahlung] as pay
queue "Queue" as mq
[Mail,\nRechnung] as mail
queue "Event\nStream" as stream
[Betrugs-\nerkennung\n(Stream)] as fraud
[Reports\n(Batch)] as rep
web --> dns
web --> cdn
web --> gw
app --> gw
partner --> gw
gw --> lb
lb --> kat
kat --> cache
kat --> kdb
gw --> cart
cart -[#C0560A]-> kat : <color:#C0560A>Preise, gRPC</color>
gw --> order
order -[#C0560A]-> pay : <color:#C0560A>gRPC</color>
order --> odb
order ..> mq
mq ..> mail
order ..> stream
stream ..> fraud
stream ..> rep
@enduml
```

Gestrichelt: asynchron. Kein Bauplan: Was braucht der Shop bei 100 Bestellungen am Tag?

<!-- Erwartung: fast nichts davon, ein Server und eine Datenbank reichen (Ausgangsbild). Jeder Baustein löst ein Problem und bringt neue mit; vorzeitige Skalierung ist ein Fehler. Die Landkarte ist zugleich die Auflösung der Aufgabe davor. -->

## Wie es weitergeht

- Vorlesung 2: Datenarchitektur, Mandantenfähigkeit & Security _(Lukas)_
- Vorlesung 3: Technische Entscheidungsfindung: Trade-offs, Stakeholder & Kontext _(Silas)_
- Vorlesung 4: Resilienz, Fehlertoleranz & Hochverfügbarkeit _(Lukas)_
- Vorlesung 5: Architekturstile _(Silas)_
- Vorlesung 6: Betrieb, Observability & Deployment _(Lukas)_
