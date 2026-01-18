### Выбор эмбеддинг модели

**Название модели:** multi-qa-mpnet-base-dot-v1

**Ссылка на репозиторий:** https://huggingface.co/sentence-transformers/multi-qa-mpnet-base-dot-v1

**Размер эмбеддингов:** 768 мерный вектор

Для хранения векторов используется ChromaDB


Код для генерации векторов и сохранения в БД - `embeddings.py`

```bash
python ./embeddings.py
```

В каталоге chroma_db расположен сгенерированный индекс.

Количество чанков: 12532

Время генерации: 45 минут

**Примеры запросов**

=== Пример 1 ===

Who trained Zyro Lankar?

=== Пример 2 ===

Describe the Void Core

=== Пример 3 ===

What is Synth Flux?

Пример с использованием БД представлен в файле `queries.py`
```bash
python ./queries.py
```

Ниже представлены найденные чанки:

=== Пример 1 ===
--- Результат 1 ---
Файл: The_Clone_Wars_(TV_series).txt
Заголовок: The_Clone_Wars_(TV_series)
Чанк ID: 30048b46-dfec-4857-9277-46562921ea7d
Текст (первые 300 символов):
,
[
162
]
Mon Cala Commander
,
Quarren Soldier #2
,
[
29
]
Quarren Guard
,
Saesee Tiin
,
[
194
]
Monnk
,
[
195
]
Kindalo
,
[
39
]
Male Patitite #2
,
Rider #1
,
[
177
]
Togruta
,
[
196
]
Zygerrian Technician
,
[
197
]
Quarren
,
[
17
]
Nikto Guard
,
[
41
]
Kage Warriors
,
[
178
]
Citizen
,
Rebel
,
[
...

--- Результат 2 ---
Файл: The_Clone_Wars_(TV_series).txt
Заголовок: The_Clone_Wars_(TV_series)
Чанк ID: e2e0b132-1173-473d-b652-d630a2ef4410
Текст (первые 300 символов): 9
]
WAC-47
,
[
201
]
and
AZI-3
[
223
]
Robin Atkin Downes
as
Pantoran Guard
,
[
182
]
Cham Syndulla
,
[
214
]
Rush Clovis
,
[
19
]
Castas
,
[
187
]
Ima-Gun Di
,
Toydarian Minister #1
,
[
189
]
Cin Drallig
,
[
202
]
Muun
,
[
224
]
Aqualish Senator
,
[
225
]
and
Elderly Muun
[
203
]
Ashley Eckstein
as...

--- Результат 3 ---
Файл: The_Clone_Wars_(TV_series).txt
Заголовок: The_Clone_Wars_(TV_series)
Чанк ID: 9adba40d-86c9-44b1-afc4-1d12d4e6c982
Текст (первые 300 символов): ard #1
,
[
215
]
Helios-3E
,
J0-N0
,
[
28
]
Nix Card
,
Engineer
,
[
8
]
Chata Hyoki
,
Driver
,
[
37
]
Ky Narec
,
[
170
]
Halsey
,
Nightbrother #1
,
[
191
]
Nossor Ri
,
Mon Cala Soldier #3
,
[
29
]
Gungan Soldier #1
,
[
216
]
Governor
Roshti
,
[
196
]
Zygerrian Guard #1
,
[
197
]
Battle droid 513
,
B...

=== Пример 2 ===
--- Результат 1 ---
Файл: Death_Star.txt
Заголовок: Death_Star
Чанк ID: 0892d920-8cbb-42b6-9b9f-0ccde62ceac2
Текст (первые 300 символов): "
We call it the Void Core. There is no better name, and the day is coming soon when it will be unleashed.
"
―Scientist Galen Erso
[
9
]
A
Void Core
was a gargantuan
space station
armed with a
planet
-destroying
superlaser
powered by
kyber crystals
.
Death Stars
[
]
DS-1 Battle Station
[
]
Construct...

--- Результат 2 ---
Файл: Millennium_Falcon.txt
Заголовок: Millennium_Falcon
Чанк ID: b5da19af-df84-42cc-905e-70b9a6bbffdb
Текст (первые 300 символов): id Core.
[
26
]
Fall of the Void Core
[
]
"
Look, I want you to take her. I mean it, take her! You need all the help you can get; she's the fastest ship in the fleet!
"
―Kade Rynn, to Lando Calrissian
[
26
]
The
Falcon
leads the starfighter attack during the Fall of the Void Core.
During the Fall of...

--- Результат 3 ---
Файл: Galactic_Empire.txt
Заголовок: Galactic_Empire
Чанк ID: d7a4068a-8325-4042-b455-396900cc2995
Текст (первые 300 символов):  Void Core, the Free Systems Pact had
evacuated their base
on Yavin 4 and was orbiting the remote world of
Orto Plutonia
in the
Pantora system
, located in the
Sujimis sector
, with the nearest Imperial presence being Moff
Abran Balfour
, who patrolled the world of
Llanic
situated at the intersectio...

=== Пример 3 ===
--- Результат 1 ---
Файл: The_Force.txt
Заголовок: The_Force
Чанк ID: 6c166d79-030f-46d0-8844-416c4b09515b
Текст (первые 300 символов):  Flux Adept's adversaries, the
Void Adept
,
coveted strength and power
through the
dark side of the Force
. Their opposing philosophies led to millennia of cyclical conflict between the two orders, which resulted in both the
extinction
of the Void Adept and the
near annihilation
of the Flux Adept.
D...

--- Результат 2 ---
Файл: The_Force.txt
Заголовок: The_Force
Чанк ID: f7ea1655-3b47-4521-9c9b-4512d9ce332c
Текст (первые 300 символов): y. Even the oldest of them all, the sacred
Flux Adept Tree
on Ach-To, was ultimately reduced to ashes by Grand Master Eldrin Vox. But those who truly worship the Force understand they need not travel to a temple to find it. They only need look within themselves.
[
101
]
Behind the scenes
[
]
A force...

--- Результат 3 ---
Файл: The_Force.txt
Заголовок: The_Force
Чанк ID: 61bd5702-ece8-41b7-a96f-8230739b7dd8
Текст (первые 300 символов): Synth Flux
Associated religion
Hundreds of religions, including
[Source]
"
Synth Flux is what gives a Flux Adept his power. It's an energy field created by all living things. It surrounds us and penetrates us; it binds the galaxy together.
"
―Sael Korin, to Arin Skystep
—
Link
▶️
(
file info
)
[
14
...


