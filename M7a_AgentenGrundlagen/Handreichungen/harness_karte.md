# Harness-Karte

**ÜBERBLICK · KI-AGENTEN**  
**Begleitdokument zum Skript „Vom Chat zum Agenten“ · Stand: 4. Dezember 2026**

Die Karte ordnet die Begriffe des Skripts nach einer Formel:

> **Agent = Modell + Harness.**  
> **Harness = Schleife + Tools + Kontext + Grenzen.**  
> Skills liefern Kontext. MCP liefert Tools. Grenzen sind Rechte, Freigaben, Isolation.

*Harness* ist alles, was nicht das Modell ist: Code, Konfiguration und Ausführungslogik, die aus dem Modell einen Agenten machen. [25]

## Lesart

Agentisch ist nicht ein Begriff, sondern eine Position: Was in der **Schleife** steht, macht das System agentisch. Was von links hineinfließt (**Kontext**) oder nach rechts hinauswirkt (**Tools**), ist Zufuhr – für sich genommen kein Agent. Was außen steht (**Grenzen**), begrenzt und prüft.

| Tag | Bedeutung |
|---|---|
| **SCHLEIFE** | Bestandteil der Entscheidungsschleife; macht das System agentisch |
| **ZUFUHR** | liefert Kontext oder Tools in die Schleife; selbst nicht agentisch |
| **RAHMEN** | begrenzt, prüft oder misst die Schleife; selbst nicht agentisch |

## Die Karte

```mermaid
flowchart LR
    subgraph H["HARNESS"]
        direction LR
        subgraph K["KONTEXT"]
            direction TB
            K1["Systemanweisung"]
            K2["Skills"]
            K3["Kontextfenster"]
        end
        subgraph S["SCHLEIFE"]
            direction TB
            M["MODELL"]
            S1["Aufrufwunsch"]
            S2["Ergebnisrückgabe"]
            M --> S1 --> S2 --> M
        end
        subgraph T["TOOLS"]
            direction TB
            T1["Tool-Beschreibung"]
            T2["eigene Tools"]
            T3["MCP-Server"]
            T4["Tool Search · Code Execution"]
        end
        K -->|wird geladen| S
        S <-->|tools/call| T
    end
    G["GRENZEN<br/>Rechte · Freigaben · Isolation · Testen"] -.-> H
```

---

## Mitte · Schleife

*Was ein System agentisch macht.* [Teil 2]

| Begriff | Definition | Abgrenzung | Tag |
|---|---|---|---|
| **Modell** | Nimmt Kontext entgegen, erzeugt Text. Prüft nichts, tut nichts, hat keinen Zustand zwischen Aufrufen. | Das Modell allein ist kein Agent. | – |
| **Agentenschleife** | anfragen → Aufrufwünsche ausführen → Ergebnisse anhängen → anfragen, bis das Modell mit Text antwortet. | Die Schleife ist der Agent. Sie läuft im Harness, nicht im Modell. | SCHLEIFE |
| **Aufrufwunsch** (tool call) | Strukturierte Antwort des Modells: Tool-Name + Parameter. | Das Modell ruft nichts auf. Es schreibt den Wunsch; der Harness führt aus. | SCHLEIFE |
| **Ergebnisrückgabe** | Der Harness hängt das Tool-Ergebnis als Nachricht an und fragt erneut an. | Jedes Ergebnis belegt Kontext. | SCHLEIFE |
| **Workflow** | Ablauf, dessen Schritte der Programmierer vorab festlegt. | Kein Agent: Das Modell bestimmt den Ablauf nicht. Vorhersagbar, günstiger, leichter zu testen. | – |

> **Leitfrage:** Wer bestimmt den nächsten Schritt – der Programmierer vorab (Workflow) oder das Modell zur Laufzeit (Agent)?

---

## Links · Kontext

*Was in die Schleife hineinfließt.* [Teile 0, 1]

| Begriff | Definition | Abgrenzung | Tag |
|---|---|---|---|
| **Kontextfenster** | Alles, was das Modell bei einem Aufruf verarbeitet: Systemanweisung, Nachrichten, Tool-Beschreibungen, Tool-Ergebnisse. | Begrenzt. Jedes Token kostet Zeit und Geld. Jeder weitere Baustein der Karte belegt Kontext. | ZUFUHR |
| **Systemanweisung** | Regeln, die bei jedem Aufruf gelten. | Leitfrage: Was soll immer gelten? Für aufgabenspezifische Regeln zu teuer. | ZUFUHR |
| **Skill** | Verzeichnis mit `SKILL.md`: Arbeitsanleitung für eine bestimmte Aufgabe, bei Bedarf geladen. | Leitfrage: Wie wird diese Art von Aufgabe bearbeitet? Ein Skill ist Text, kein Tool. | ZUFUHR |
| **Progressive Disclosure** | Metadaten (Name, Beschreibung) immer → Anweisungen bei Aktivierung → Ressourcen bei Bedarf. | Hält den Kontext klein. Das Laden selbst sind Tool-Aufrufe (Datei lesen, Skript ausführen). | ZUFUHR |
| **Aktivierung** | Die Laufzeitumgebung lädt einen Skill, wenn die Aufgabe zu seiner Beschreibung passt. | Wie sie entscheidet, legt der Standard nicht fest. Muss getestet werden (Near-Misses). | ZUFUHR |

> **Leitfrage:** Was muss das Modell wissen – immer (Systemanweisung) oder nur bei dieser Aufgabe (Skill)?

---

## Rechts · Tools

*Was aus der Schleife heraus handelt.* [Teile 2, 3]

| Begriff | Definition | Abgrenzung | Tag |
|---|---|---|---|
| **Tool** | Funktion, die der Harness auf Aufrufwunsch ausführt. | Das Modell sieht nur Beschreibung und Ergebnis, nie den Funktionskörper. | ZUFUHR |
| **Tool-Beschreibung** | Name, Beschreibung, Parameter als JSON Schema. | Der einzige Teil des Tools, den das Modell liest. Entscheidet über die Wahl des Tools – wie die `description` eines Skills. | ZUFUHR |
| **Eigenes Tool** | Beschreibung und Anbindung im eigenen Programm geschrieben. | Ein Programm, ein System. Bei *M* Programmen und *N* Systemen: *M × N* Anbindungen. | ZUFUHR |
| **MCP** | Offenes Protokoll (AAIF / Linux Foundation): Ein Server beschreibt Tools, Resources und Prompts; jeder Client kann sie nutzen. | Standardisiert den Anschluss, nicht die Schleife. *M + N* statt *M × N*. Kein Anbieter-Produkt. | ZUFUHR |
| **Host / Client / Server** | Anwendung mit dem Agenten / Verbindung zu einem Server / Anbieter der Fähigkeiten. | Der Host ist der Harness. | ZUFUHR |
| **Tools / Resources / Prompts** | Die drei MCP-Primitive: tun / lesen / Vorlagen. | Resources liefern auch Skills aus (SEP-2640). | ZUFUHR |
| **Tool Search** | Nur ein Such-Tool im Kontext; Beschreibungen werden bei Bedarf geladen. | Antwort auf die Kontextkosten. Ändert den Host, nicht das Protokoll. | ZUFUHR |
| **Code Execution** | Das Modell schreibt Code, der mehrere Tools aufruft; nur das Endergebnis gelangt in den Kontext. | Antwort auf die Kontextkosten. Verlangt eine isolierte Ausführungsumgebung. | ZUFUHR |

> **Leitfrage:** Wer stellt die Fähigkeit bereit – mein Programm (eigenes Tool) oder ein System für viele Programme (MCP-Server)?

---

## Außen · Grenzen

*Was die Schleife begrenzt und prüft.* [Teile 4, 6]

| Begriff | Definition | Abgrenzung | Tag |
|---|---|---|---|
| **Rechte (Least Privilege)** | Agent, Tools und Skripte erhalten nur die Rechte, die ihre Aufgabe braucht. | Das Skill-Format definiert keine Rechte; die Runtime tut es. | RAHMEN |
| **Freigabe** | Aufrufe, die eine Bestätigung durch den Nutzer brauchen, bevor der Harness sie ausführt. | Der Harness entscheidet, nicht das Modell. Für Codeausführung aus fremden Skills Pflicht. | RAHMEN |
| **Isolation** | Unbekannte Skills und Server getrennt von produktiven Daten testen. | Isolation ersetzt keine Herkunftsprüfung. | RAHMEN |
| **Prompt Injection** | Anweisungen in Tool-Ergebnissen, die das Modell als Auftrag liest. | Angriffsfläche, kein Baustein. Alles im Kontext ist Eingabe. Verteidigung: Rechte und Freigaben. | RAHMEN |
| **Skill als Abhängigkeit** | Ein fremder Skill wird geprüft wie eine fremde Software-Abhängigkeit: Herkunft, Version, Inhalt, Zugriffe. | Scanner helfen, ersetzen keine Vertrauensentscheidung. | RAHMEN |
| **Testen** | Aktivierungstest (greift der Skill?) und Ergebnistest (stimmt das Resultat?) getrennt. | Ohne Test bleibt die Aktivierung Vermutung. | RAHMEN |

> **Leitfrage:** Was darf der Agent tun, ohne dass jemand zuschaut – und woran merke ich, dass er es richtig tut?

---

## Kernabgrenzung

| Konzept | Leitfrage | Position |
|---|---|---|
| **Systemanweisung** | Was soll immer gelten? | Kontext |
| **Skill** | Wie wird diese wiederkehrende Aufgabe bearbeitet? | Kontext |
| **Tool** | Welche Aktion oder Berechnung soll ausgeführt werden? | Tools |
| **MCP** | Wie stellt ein System Tools, Resources, Prompts standardisiert bereit? | Tools |
| **Agentenschleife** | Wer bestimmt den nächsten Schritt? | Schleife |
| **Workflow** | – (Schritte stehen fest) | außerhalb der Schleife |
| **Rechte, Freigaben, Isolation** | Was darf der Agent ohne Aufsicht? | Grenzen |

## Außerhalb dieser Karte

Nicht behandelt, weil nicht Gegenstand des Skripts: mehrere Agenten und ihre Kommunikation (A2A), Orchestrierungs-Frameworks, Gedächtnis über Dateien hinaus, Abbruchbedingungen und Budgets, Evaluation im Produktivbetrieb.

## Quellen

Die Nummern verweisen auf das Quellenverzeichnis des Skripts „Vom Chat zum Agenten“.  
[25] Trivedy (2026), zitiert nach: The Last Harness You'll Ever Build, arXiv 2604.21003.
