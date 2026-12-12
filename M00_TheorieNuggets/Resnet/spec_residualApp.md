# spec.md – Superposition im 2D-Residualstrom

*Lern-App zum Toy Model of Superposition (Elhage et al. 2022) · Stand 12.12.2026 · reverse-engineered aus v2*

## 1 Zweck und Zielgruppe
Lernende (DQR 5–6, Workshop/Unterricht am Beamer) sollen erfahren, wie ein Netz **mehr Merkmale als Dimensionen** speichert (Superposition), warum dabei **Übersprechen** entsteht, wie **Bias + ReLU** es herausfiltern und warum das nur bei **dünn besetzten Merkmalen (Sparsity)** funktioniert.

## 2 Fachmodell
- n = 5 oder 6 Merkmale, 2D-Engpass. Jedes Merkmal i hat einen Vektor wᵢ (Richtung und Länge).
- Einpacken: h = Σ xⱼ·wⱼ (xⱼ ∈ {0, 1} aus der Eingabe). Auslesen: x̂ᵢ = ReLU(wᵢ·h + b), ein gemeinsamer Bias b.
- Bewertung je Merkmal: *erkannt* (aktiv, x̂ > 0,05), *verloren* (aktiv, x̂ ≤ 0,05), *Geist* (inaktiv, x̂ > 0,05), *korrekt unterdrückt*; dazu MSE über alle Merkmale.
- Training: Gradientenabstieg auf L = Σ Iᵢ·(xᵢ − x̂ᵢ)², Iᵢ = dⁱ (d ∈ {0,7; 0,9; 1}); Trainingsdaten: Merkmal mit Wahrscheinlichkeit 1 − S aktiv, Wert 1 oder gleichverteilt in [0, 1]. Gelernt werden alle wᵢ und b.

## 3 Funktionsbereiche
| Bereich | Inhalt |
|---|---|
| ① Engpass | Ebene mit Einheitskreis, Vektoren wᵢ, Summenpfeil h, Winkel zwischen benachbarten repräsentierten Vektoren; Umschalter 5/6; Merkmals-Schalter (0/1); Auto-Anordnung (Abstoßung), Zufällig mischen, Geister-Szenario |
| ② Auslesen | Formel, Bias-Regler [−1,2; +0,6], Anzeige des sauberen Bias-Fensters, Tabelle wᵢ·h → +b → ReLU je Merkmal, didaktischer Hinweis passend zur Lage |
| ③ Ergebnis | Gesamtstatus (Geister/verloren, MSE), je Merkmal Real- und Erkannt-Balken auf gemeinsamer Skala mit Statusplakette |
| ④ Training | Sparsity S [0; 0,99], Wichtigkeit, Wertart, zwei Presets, Trainieren/Stoppen, Zufallsinitialisierung, Schritt, geglätteter Loss mit Verlauf, Abschlussmeldung, einklappbarer Hintergrund |

## 4 Invarianten
- **I1** Alle Anzeigen ①–③ zeigen jederzeit denselben Modellzustand (wᵢ, b, Eingabe).
- **I2** Ein Merkmal mit ‖wᵢ‖ < 0,3 gilt als „ohne eigene Richtung“ und wird abgeschwächt dargestellt.
- **I3** Bias-Fenster: DET − min‖wᵢ‖² < b ≤ DET − max wᵢ·wⱼ (DET = 0,05, gilt für genau ein aktives Merkmal).
- **I4** Höchstens ein Vorgang (Abstoßung *oder* Training) läuft gleichzeitig; jede manuelle Änderung beendet ihn.

## 5 Akzeptanzkriterien (EARS)
- **A1** Die App soll beim Start ein reguläres Fünfeck (‖wᵢ‖ = 1), b = −0,40 und nur 🐶 aktiv zeigen; Status „fehlerfrei“, MSE 0,032.
- **A2** Wenn die Lehrkraft eine Pfeilspitze zieht, soll die App nur die Richtung dieses Vektors ändern und alle Bereiche sofort aktualisieren.
- **A3** Wenn das Geister-Szenario gewählt wird, soll die App ein Sechseck mit 🐶 und ⛵ aktiv zeigen und 🛞 als Geist mit x̂ = 0,60 ausweisen.
- **A4** Wenn das Preset „sehr dünn“ (S = 0,98, d = 0,9, Wert 1) trainiert wird, soll in der Regel ein Fünfeck mit ‖wᵢ‖ ≈ 1,2 und b ≈ −0,5 entstehen.
- **A5** Wenn das Preset „mittel“ (S = 0,75, d = 0,7, Werte in [0, 1]) trainiert wird, soll ein Kreuz aus antipodalen Paaren mit einem verworfenen Merkmal entstehen.
- **A6** Falls das Training bei hoher Sparsity mit einem verworfenen Merkmal endet, dann soll die App auf ein mögliches lokales Minimum hinweisen.
- **A7** Falls b > 0 und kein Merkmal aktiv ist, dann soll die App die Geister als Folge des positiven Bias erklären.
- **A8** Solange der Bildschirm im Querformat ist, soll die App vollständig und ohne Scrollen sichtbar sein; im Hochformat soll sie untereinander fließen.

## 6 Abgrenzung
Kein Bias pro Merkmal, keine Eingabewerte außer 0/1 im Testbereich, keine Speicherung, keine Mehrsprachigkeit (UI deutsch).
