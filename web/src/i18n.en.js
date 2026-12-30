import {latin} from './i18n.names.js';
// English dictionary for i18n.js. One line per string: Russian|English.
// PATTERNS cover strings assembled from parts (numbers, names).
const DICT=`
Алматы: 3D-карта|Almaty: 3D map
Исследуйте Алматы в 3D прямо в браузере. Пройдитесь по улицам, поднимитесь над городом и посмотрите, как загораются вечерние огни.|Explore Almaty in 3D in your browser. Walk the streets, rise above the city and watch the evening lights come on.
Загружаю город|Loading the city
Строю город|Building the city
Готовлю вид|Preparing the view
готово|done
Адрес, улица или место|Address, street or place
Поиск|Search
Разделы|Sections
Маршрут|Route
Места|Places
Слои|Layers
Режимы|Modes
Солнце|Sun
Съёмка|Filming
Вид|View
Откуда|From
Куда|To
Поменять точки местами|Swap the points
На машине|By car
Пешком|On foot
Где я|My location
Сбросить|Reset
Вести по маршруту|Start guidance
Остановить|Stop
Знаковые места|Landmarks
Высота домов, м|Building height, m
От|From
До|To
Высота от, м|Height from, m
Высота до, м|Height to, m
Показать все здания|Show all buildings
Оформление|Appearance
Стиль карты|Map style
Карта|Map
Белый макет|White model
Цвет зданий|Building colour
Белый|White
По высоте|By height
По назначению|By use
По надёжности высоты|By height reliability
Дата|Date
Местное время|Local time
Время суток|Time of day
Ключ: время суток|Key: time of day
Поставить ключ: время суток|Add a key: time of day
20 мар|20 Mar
21 июн|21 Jun
22 сен|22 Sep
21 дек|21 Dec
Показать как сейчас|Show current time
Перспектива|Perspective
Как чертёж|Like a drawing
Как в жизни|True to life
Наклон|Tilt
К горизонту|To the horizon
Сверху|From above
Поворот|Rotation
Весь город|Whole city
Вид на горы|Mountain view
Управление|Controls
Два пальца на тачпаде|Two fingers on the trackpad
Крутят карту|Rotate the map
Двигают карту|Move the map
Двигать|Move
Крутить и наклонять|Rotate and tilt
Крутить|Rotate
Наклонять|Tilt
Приближать|Zoom
Стрелки|Arrow keys
Щипок или колесо мыши|Pinch or mouse wheel
Двигают, с Shift крутят|Move; with Shift, rotate
Один палец|One finger
Щипок|Pinch
Поворот двумя пальцами|Two-finger twist
Два пальца вверх или вниз|Two fingers up or down
Зажмите и тяните|Press and drag
Два пальца|Two fingers
Shift и тяните|Shift and drag
Объект|Object
Плоская или объёмная карта|Flat or 3D map
Потяните, чтобы крутить и наклонять. Нажмите, чтобы север был сверху|Drag to rotate and tilt. Click to put north up
Повернуть карту на север|Turn the map north
Приблизить|Zoom in
Отдалить|Zoom out
Включить светлую тему|Switch to light theme
Включить тёмную тему|Switch to dark theme
Скрыть интерфейс (H)|Hide the interface (H)
Скрыть интерфейс|Hide the interface
Вернуть интерфейс (Esc)|Show the interface (Esc)
Вернуть интерфейс|Show the interface
Источники данных|Data sources
© участники|© contributors to
, Microsoft, Overture Maps. Рельеф FABDEM (Copernicus, CC BY-NC-SA 4.0), высоты домов — GlobalBuildingAtlas (CC BY-NC 4.0). Замеры по снимкам Esri, Maxar. Горы и земля: contains modified Copernicus Sentinel data 2026. Глубина метро: Википедия|, Microsoft, Overture Maps. Terrain: FABDEM (Copernicus, CC BY-NC-SA 4.0); building heights: GlobalBuildingAtlas (CC BY-NC 4.0). Measurements from Esri, Maxar imagery. Mountains and ground: contains modified Copernicus Sentinel data 2026. Metro depths: Wikipedia
юг|south
юго-запад|south-west
запад|west
северо-запад|north-west
север|north
северо-восток|north-east
восток|east
юго-восток|south-east
сверху|from above
нет|off
Сумерки, солнце под горизонтом|Twilight, the sun is below the horizon
Ночь|Night
Видеокарта не даёт такой размер, выберите меньше|The graphics card cannot make this size, choose a smaller one
Не хватило памяти, выберите размер меньше|Out of memory, choose a smaller size
Детализировано|Detailed
Детальные районы|Detailed districts
Машины|Cars
Люди|People
Велосипеды и самокаты|Bicycles and scooters
Граница города|City boundary
Районы города|City districts
Движение грунта|Ground movement
Магистрали|Main roads
Улицы и проезды|Streets and drives
Тротуары|Pavements
Парковки|Parking
Зелень|Greenery
Вода|Water
Спортплощадки|Sports pitches
Железная дорога|Railway
Деревья|Trees
Здания|Buildings
Канатные дороги|Cable cars
Метро|Metro
Тоннели и пути|Tunnels and tracks
Станции|Stations
Входы|Entrances
Приглушить город|Dim the city
Названия улиц|Street names
Номера домов|House numbers
Места и вершины|Places and peaks
замер по снимку на этом участке|measured from imagery on this section
замер по снимку, среднее по улице|measured from imagery, street average
число полос × норма 3,5 м|lane count × 3.5 m standard
типовая ширина для такого класса|typical width for this road class
Закрыть|Close
Отсюда|From here
Сюда|To here
Скопировать|Copy
Частный дом|Private house
Мечеть|Mosque
Транспорт|Transport
Спорт|Sport
Высота|Height
Этажей|Floors
Площадь|Area
Точность|Accuracy
Примерно, до верхней точки|Approximate, to the highest point
Измерено|Measured
Модель по съёмкам и фото|Model based on imagery and photos
Координаты|Coordinates
Рассмотреть станцию|Look at the station
Глубина|Depth
Эскалатор|Escalator
Входов|Entrances
О глубине|About the depth
Конструкция|Structure
Высота рельсов|Rail elevation
Платформа|Platform
Открыта|Opened
Сооружение|Structure
Точка на карте|Point on the map
Проезд без названия|Unnamed drive
Одностороннее движение|One-way
Ширина|Width
Полос|Lanes
Введите адрес или нажмите на здание на карте.|Type an address or click a building on the map.
Начало|Start
Вы на месте|You have arrived
Налево|Turn left
Направо|Turn right
Плавно налево|Bear left
Плавно направо|Bear right
Разворот|U-turn
Прямо|Straight on
Въезд на кольцо|Enter the roundabout
Съезд с кольца|Exit the roundabout
До одной из точек нет дороги. Выберите место ближе к улице.|No road reaches one of the points. Pick a spot closer to a street.
Без учёта пробок и перекрытий|Traffic and closures not included
По тротуарам, дорожкам и улицам|Along pavements, paths and streets
Улица|Street
Адрес|Address
Доступ к местоположению запрещён в браузере.|Location access is blocked in the browser.
Не удалось определить местоположение.|Could not determine your location.
Вы сейчас за пределами карты.|You are outside the map.
Моё местоположение|My location
Жильё|Housing
Жилой дом|Apartment block
Общежитие|Dormitory
Торговля и бизнес|Retail and business
Торговля|Retail
Коммерция|Commercial
Офисы|Offices
Гостиница|Hotel
Учёба и медицина|Education and health
Школа|School
Детский сад|Kindergarten
Колледж|College
Вуз|University
Медицина|Healthcare
Общественные|Public
Общественное|Public building
Храм|Church
Достопримечательность|Landmark
Промышленные и служебные|Industrial and service
Производство|Industry
Склад|Warehouse
Гаражи|Garages
Навес|Canopy
Служебное|Service building
Стройка|Construction
Здание|Building
Тип не указан|Type not specified
371,5 м, на горе Кок-Тобе|371.5 m, on Kok-Tobe hill
Высокогорный каток, 1691 м|High-mountain ice rink, 1691 m
Торговый центр, 2006 и 2013|Shopping centre, 2006 and 2013
Купол 19 м, четыре минарета|19 m dome, four minarets
Бизнес-центр|Business centre
Деревянный собор, 1907|Wooden cathedral, 1907
Театр драмы|Drama theatre
Вход в парк и фонтан|Park entrance and fountain
Показать на карте|Show on the map
Вся линия|Whole line
Под землёй|Underground
Детализация|Detail
Точная белая геометрия|Precise white geometry
Знаковые здания города|Landmark buildings of the city
Едут по полосам, стоят на парковках|Drive in lanes, park in car parks
Прохожие, видны при приближении|Passers-by, visible up close
Едут по дорожкам и тротуарам|Ride on paths and pavements
Обычные дома|Ordinary buildings
Простые объёмы|Simple volumes
Дороги и транспорт|Roads and transport
Улицы, парковки, рельсы|Streets, parking, rails
Природа и отдых|Nature and leisure
Парки, деревья, вода|Parks, trees, water
Подписи и границы|Labels and boundaries
Подписи|Labels
Улицы, дома, места|Streets, houses, places
Границы|Boundaries
Город и районы|City and districts
Измерения со спутника|Satellite measurements
Sentinel-1, мм в год|Sentinel-1, mm per year
до 6 м|under 6 m
выше 60 м|over 60 m
Оценка по похожим домам|Estimated from similar buildings
Один источник|One source
Подтверждена двумя и более|Confirmed by two or more
Задана вручную|Set by hand
Источники расходятся|Sources disagree
Выключено|Off
Всё включено|All on
Дымка|Haze
Синева неба|Sky blueness
Размер солнца|Sun size
Чёткость края|Edge sharpness
Ореол|Halo
Небо и воздух|Sky and air
К солнцу|Face the sun
Небо видно, когда в кадре есть горизонт. Днём солнце бывает выше кадра.|The sky shows when the horizon is in view. At midday the sun may be above the frame.
Односводчатая, мелкого заложения|Single-vault, shallow
Односводчатая с боковыми платформами, мелкого заложения|Single-vault with side platforms, shallow
Колонная, мелкого заложения|Column station, shallow
Колонная трёхсводчатая, глубокого заложения|Three-vault column station, deep
Пилонная трёхсводчатая, глубокого заложения|Three-vault pylon station, deep
Время и ракурс|Time and angle
Наборы|Presets
Название своего набора|Name of your preset
Мой набор|My preset
Сохранить|Save
Сбросить всё|Reset all
Фотореализм|Photorealism
Свет, небо и воздух как на снимке. Время суток берётся из раздела «Солнце».|Light, sky and air as in a photo. Time of day is taken from the Sun section.
Цвета домов и земли|Building and ground colours
Фасады|Facades
Швы и облицовка|Joints and cladding
Разнобой оттенков|Shade variation
Панели, кирпичи и вставки отличаются друг от друга|Panels, bricks and inserts differ from each other
Потёки и пыль|Streaks and dust
Шероховатость|Roughness
Мелкое зерно бетона, штукатурки, кирпича и кровли. Видно вблизи|Fine grain of concrete, plaster, brick and roofing. Visible up close
Окна дальних домов|Windows of distant buildings
Отражение в стекле|Glass reflections
Неровность стекла|Glass waviness
Соседние окна отражают разные куски неба|Neighbouring windows reflect different parts of the sky
Синева стекла|Glass blueness
Шторы|Curtains
Горящие окна|Lit windows
Загораются, когда солнце садится|Come on as the sun sets
Яркость окон|Window brightness
Дороги и земля|Roads and ground
Фактура|Texture
Зерно асфальта, трава, камни, брусчатка|Asphalt grain, grass, stones, paving
Неровности|Bumps
Заметнее всего при низком солнце|Most visible with a low sun
Отблески|Glints
Небо и солнце на асфальте и плитке|Sky and sun on asphalt and tiles
Живая земля|Lived-in ground
Сухая трава, пыль, тропы|Dry grass, dust, trails
Потёртость разметки|Road marking wear
0 — краска как новая|0 — paint like new
Разный асфальт|Varied asphalt
Оттенок каждой улицы, колеи, пыль у бордюра|Per-street shade, ruts, dust at the kerb
Заплатки и трещины|Patches and cracks
Швы, латки, залитые битумом трещины, люки|Seams, patches, bitumen-filled cracks, manholes
Рябь|Ripples
Отражение|Reflection
Небо и дома в воде|Sky and buildings in the water
Солнечная дорожка|Sun glitter
Пена на реках|River foam
Больше на быстром течении. Скорость и направление — по уклону русла|More in fast water. Speed and direction follow the riverbed slope
Дно у берега|Bed near the shore
Светлее на мелководье|Lighter in the shallows
Течение и рябь|Flow and ripples
Реки текут по уклону русла, по озёрам идёт рябь. 0 — вода замерла. Пока вода в кадре, карта рисуется непрерывно|Rivers flow downhill, lakes ripple. 0 — still water. While water is in view the map redraws continuously
Ночной свет|Night light
Фонари|Street lamps
Свет на земле, кронах и стенах|Light on the ground, tree crowns and walls
Свет у зданий|Light around buildings
Торговые центры, магазины, входы и подъезды|Shopping centres, shops and entrances
Радиус света|Light radius
Вывески и подсветка|Signs and accent lighting
Вывески, витрины и световые линии на домах|Signs, shop windows and light lines on buildings
Листва вблизи|Foliage up close
Густота|Density
Меньше — больше просветов в кронах|Lower — more gaps in the crowns
Деревья и ветви отличаются друг от друга|Trees and branches differ from each other
Просвет на солнце|Backlight
Листва светится против солнца|Leaves glow against the sun
Глубина кроны|Crown depth
Внутри и снизу темнее|Darker inside and below
Сочность зелени|Green richness
Горы и земля|Mountains and ground
Яркость|Brightness
Насыщенность|Saturation
Рельеф поверхности|Surface relief
Мелкие гребни, камни и кочки|Small ridges, stones and tussocks
Лес|Forest
Отдельные кроны вблизи|Individual crowns up close
Рисунок камня|Rock pattern
Глубина ущелий|Gorge depth
Впадины темнее, гребни светлее|Hollows darker, ridges lighter
Граница снега|Snow line
м|m
мм|mm
км|km
м/с|m/s
Над уровнем моря. Ледники со снимка остаются всегда|Above sea level. Glaciers from the imagery always stay
Свет|Light
Экспозиция|Exposure
Светлее или темнее весь кадр|Whole picture lighter or darker
Автоэкспозиция|Auto exposure
Тёмный кадр светлеет, светлый темнеет. Ночью почти не действует|A dark frame brightens, a bright one darkens. Has little effect at night
Сила солнца|Sun strength
Свет неба в тени|Sky light in shadows
Теплота солнца|Sun warmth
100 % — как в природе|100 % — as in nature
Мягкость теней|Shadow softness
Небо|Sky
Пыль в воздухе|Dust in the air
Чем больше, тем белее небо и ярче зарево|The more, the whiter the sky and the brighter the glow
Синева|Blueness
Яркость неба|Sky brightness
Собранность зарева|Glow focus
Больше — узкий ореол у солнца|Higher — a narrow halo around the sun
Облака|Clouds
Сколько облаков|Cloud cover
Плотность|Density
Больше — резче край|Higher — sharper edge
Размер|Size
Вытянутость|Stretch
Низ облаков над городом. Горы могут подниматься выше|Cloud base above the city. Mountains may rise higher
Толщина|Thickness
Тени на земле|Shadows on the ground
Облака под камерой|Clouds below the camera
Когда камера выше облаков, они закрывают город|When the camera is above the clouds they hide the city
Сдвиг|Offset
Меняет рисунок неба|Changes the sky pattern
Ветер|Wind
Облака движутся, кадр обновляется постоянно|Clouds move, the picture updates continuously
Видимость|Visibility
Высота слоя|Layer height
Яркость дымки|Haze brightness
Отражения|Reflections
Дома и деревья|Buildings and trees
В стекле и воде. То, чего нет в кадре, отражается силуэтом|In glass and water. What is out of frame reflects as a silhouette
Свет в тени|Light in shadows
Дома заслоняют небо|Buildings block the sky
Узкий двор темнее открытой площади|A narrow yard is darker than an open square
Отсвет от стен|Bounce off walls
Освещённая стена подсвечивает тень напротив|A sunlit wall lights the shadow opposite
Затенение углов|Corner occlusion
Сила|Strength
Радиус|Radius
Камера|Camera
Сочность плёнки|Film richness
Глубина теней и цвет до цветокоррекции|Shadow depth and colour before grading
Контраст|Contrast
Баланс белого|White balance
Меньше нуля — холоднее|Below zero — cooler
Свечение ярких мест|Bloom
Тёмные края|Vignette
Открытка|Postcard
Прозрачно|Clear air
Марево|Heat haze
Снег в горах|Snow in the mountains
Зимний смог|Winter smog
Пасмурно|Overcast
Утро|Morning
День|Day
Золотой час|Golden hour
Закат|Sunset
Сумерки|Twilight
Смог|Smog
Видимость в смоге|Visibility in smog
Дальше этого расстояния дома не видны|Buildings beyond this distance are not visible
Верхняя граница|Upper limit
Над уровнем моря. Центр города — около 800, Кок-Тобе — 1100. Выше границы воздух чистый|Above sea level. City centre about 800, Kok-Tobe 1100. The air is clear above the limit
Чёткость кромки|Edge sharpness
Больше — смог обрывается ровной линией, как при сильной инверсии|Higher — smog ends in a flat line, as in a strong inversion
Гуще у земли|Thicker near the ground
Копоть|Soot
0 — белый туман, 100 — чёрный смог|0 — white fog, 100 — black smog
Оттенок|Tint
Меньше нуля — сизый, больше — жёлто-бурый|Below zero blue-grey, above zero yellow-brown
Свечение у солнца|Glow near the sun
Смог светлее в стороне солнца|Smog is lighter towards the sun
Приглушает солнце|Dims the sun
Под смогом солнце слабее, тени мягче|Under smog the sun is weaker and shadows softer
Волны кромки|Edge waves
Неоднородность|Unevenness
Где-то гуще, где-то реже|Thicker in places, thinner in others
Размер пятен|Patch size
Меняет рисунок пятен и волн|Changes the pattern of patches and waves
Свет города ночью|City light at night
Смог светится над фонарями|Smog glows above the lamps
Движение|Movement
Смог медленно плывёт, кадр обновляется постоянно|Smog drifts slowly, the picture updates continuously
Зимняя инверсия|Winter inversion
Лёгкая дымка|Light haze
Чёрный смог|Black smog
Жёлтая мгла|Yellow murk
Сизый вечер|Blue-grey evening
Низкий слой|Low layer
Молочный туман|Milky fog
Рассеивается|Clearing
Снимок|Snapshot
Камера стоит — картинка сама становится чище. Лучше вместе с «Фотореализмом».|While the camera is still the picture refines itself. Best with Photorealism.
Файл|File
Сохранить PNG|Save PNG
Кадров|Samples
Больше — чище тени и размытие, но дольше|More — cleaner shadows and blur, but slower
Радиус солнца на небе. В природе 0,27°|Radius of the sun in the sky. In nature 0.27°
Размытие вне фокуса|Out-of-focus blur
Сильное размытие делает город похожим на макет|Strong blur makes the city look like a miniature
Расстояние фокуса|Focus distance
100 % — середина экрана, больше — дальше|100 % — centre of the screen, more is farther
Длинная сторона|Long side
Обычный|Normal
Быстро|Fast
Лучшее качество|Best quality
Макет|Miniature
Снег|Snow
Снег на склонах, крышах и деревьях. Реки и каналы сухие, озёра подо льдом. В горах работают бугели и ленты, на трассах — лыжники.|Snow on slopes, roofs and trees. Rivers and channels are dry, lakes iced over. Ski lifts run in the mountains and skiers are on the pistes.
Нижняя граница|Lower limit
Над уровнем моря. 500 — снег во всём городе, 1400 — от Медеу и выше|Above sea level. 500 — snow across the city, 1400 — from Medeu up
Покров на земле|Ground cover
На деревьях|On trees
На крышах|On roofs
Сухие реки и каналы|Dry rivers and channels
Русла, арыки, бассейны и фонтаны без воды — во всём городе, не только выше границы снега|Riverbeds, ditches, pools and fountains without water, citywide, not only above the snow line
Лёд на водоёмах|Ice on water bodies
Сайран и другие озёра|Sayran and other lakes
Снег на льду|Snow on ice
Сколько льда занесено снегом|How much of the ice is snowed over
Трассы|Pistes
Лыжники|Skiers
Ночью едут только по освещённым трассам|At night they ski only the lit pistes
Скорость|Speed
Прожекторы трасс|Piste floodlights
Свет мачт вдоль освещённых трасс. Виден с «Фотореализмом» после заката|Mast lights along the lit pistes. Visible with Photorealism after sunset
Зима в горах|Winter in the mountains
Снег в городе|Snow in the city
Первый снег|First snow
Метель прошла|After the blizzard
Плотность движения|Traffic density
100 % — обычный день, 200 % и больше — час пик|100 % — ordinary day, 200 % and up — rush hour
Припаркованные|Parked cars
Сколько мест на парковках и у обочин занято|Share of parking and kerbside spots taken
Скорость машин|Car speed
0 — плавно останавливаются|0 — they roll to a stop
Количество людей|Number of people
Скорость шага|Walking speed
0 — останавливаются|0 — they stop
Велосипеды|Bicycles
Часть из них — курьеры с коробом|Some are couriers with delivery boxes
Самокаты|Scooters
Скорость езды|Riding speed
В движении|Moving
Меньше машин ночью|Fewer cars at night
Фары ночью|Headlights at night
Меньше людей ночью|Fewer people at night
Меньше ночью|Fewer at night
Фонари ночью|Lights at night
Машины и люди не загрузились|Cars and people failed to load
Вершина|Peak
Вход|Entrance
модель не загрузилась|the model failed to load
Алатауский район|Alatau District
Алмалинский район|Almaly District
Ауэзовский район|Auezov District
Бостандыкский район|Bostandyk District
Жетысуский район|Zhetysu District
Медеуский район|Medeu District
Наурызбайский район|Nauryzbay District
Турксибский район|Turksib District
Белое небо|White sky
Заменяет фон за горами белым|Makes the background behind the mountains white
Объектив|Lens
Меньше — шире. Обычный вид — 35–50 мм|Lower is wider. A normal view is 35–50 mm
Крен|Roll
Дрожание руки|Hand shake
Размытие фона|Background blur
Видно на кадре и в черновике, не на карте|Shown in stills and drafts, not on the map
Без ключа — на точке взгляда|Without a key — at the look-at point
Видно на кадре и в черновике|Shown in stills and drafts
Сила «Фотореализма»|Photorealism strength
0 — белый макет|0 — white model
Рост зданий|Building growth
Изометрия|Isometry
1 — взгляд издалека без перспективы, как в обычном виде карты|1 — a distant view without perspective, as in the normal map view
Экспозиция кадра|Frame exposure
Действует и на белый макет. Для затемнений и вспышек|Also affects the white model. For fades and flashes
9:16, вертикальный 4K|9:16, vertical 4K
1:1, квадрат|1:1, square
2,39:1, широкий|2.39:1, wide
мягко|soft
очень мягко|very soft
разгон, без остановки|ease in, no stop
с ходу, торможение|running start, ease out
с ходу и без остановки|running start, no stop
плавно|smooth
ровно|linear
скачком|jump
Браузер не смог воспроизвести музыку|The browser could not play the music
Сначала задайте значение|Set a value first
Это облёт: возьмите начало и конец из вида или превратите его в точки|This is an orbit: take its start and end from the view or turn it into points
Закреплено: сначала снимите замок|Locked: unlock first
Сохраняю…|Saving…
Сохранено в браузере|Saved in the browser
Браузер не дал сохранить: скачайте файл|The browser refused to save: download the file
Нет такого ролика|No such film
Ролик изменился на диске: показана новая версия|The film changed on disk: showing the new version
ролик|film
Ролик|Film
Сначала завершите запись движения|Finish recording the movement first
Подготовка карты…|Preparing the map…
Останавливаю…|Stopping…
Отмена|Cancel
Скачать готовый MP4|Download the MP4
Видео готово|The video is ready
Экспорт отменён|Export cancelled
Открываю ролики…|Opening films…
Первый ролик|First film
Открываю карту|Opening the map
Снять замок: агент и вы снова сможете менять|Unlock: you and the agent can edit again
Закрепить в этом плане: не изменит ни агент, ни случайная правка|Lock in this shot: neither the agent nor an accidental edit will change it
Планы|Shots
Длительность плана. С Shift ключи растягиваются вместе с ним|Shot length. With Shift the keys stretch with it
облёт|orbit
пролёт|fly-through
включено|on
выключено|off
Пометки|Notes
Пауза (пробел)|Pause (Space)
Смотреть (пробел)|Play (Space)
Остановить запись|Stop recording
Записать пролёт|Record a fly-through
Записать всё изменённое|Key all changes
Точка|Point
Поставить точку камеры на этой секунде (P)|Add a camera point at this second (P)
Точка камеры и все изменённые параметры — на эту секунду (K)|Camera point and all changed parameters at this second (K)
Вернуть кадр|Revert frame
Отбросить изменения, которые не записаны ключом|Discard changes that are not keyed
Автоключ|Auto key
Любое изменение ползунка сразу становится ключом на этой секунде|Any slider change immediately becomes a key at this second
В начало|To the start
Отменить (⌘Z)|Undo (⌘Z)
Вернуть (⇧⌘Z)|Redo (⇧⌘Z)
Закрыть съёмку|Close filming
точка на карте|point on the map
. Найдите вид и возьмите из него начало или конец.|. Find a view and take the start or end from it.
Начало из вида|Start from view
Конец из вида|End from view
Расстояние, м|Distance, m
Высота, м|Height, m
Сторона, °|Bearing, °
Взгляд выше, м|Look higher by, m
Встаньте на нужную секунду шкалы, найдите вид и нажмите «Точка». Или запишите пролёт рукой.|Go to a second on the timeline, find a view and press Point. Or record a fly-through by hand.
Облёт выбранного дома|Orbit the selected building
Облёт центра кадра|Orbit the frame centre
Превратить в точки|Convert to points
Разгон и остановка|Easing
Сначала снимите замок камеры|Unlock the camera first
Торможение в конце, с|Braking at the end, s
Мягкая остановка|Soft stop
Очень плавно|Very smooth
Точка камеры|Camera point
Секунда|Second
Убрать точку|Remove point
Пометка|Note
Убрать пометку|Remove note
Значение|Value
Плавность, с|Fade, s
За сколько секунд слой проявится или погаснет, начиная с этого ключа. 0 — сразу|Seconds for the layer to fade in or out from this key. 0 — instantly
До следующего ключа|Until the next key
Убрать ключ|Remove key
Кадр|Frame
Лист кадров|Contact sheet
Черновик|Draft
Финал|Final
движение ровное|motion is smooth
Открыть отдельно|Open separately
План закреплён|The shot is locked
3D-текст|3D text
Добавить слой в точке взгляда|Add a layer at the look-at point
Нужно число|A number is required
Проверьте интервал, ширину, толщину (100–900) и отступы|Check the interval, width, weight (100–900) and spacing
Текст|Text
Показать|Show
Скрыть|Hide
Удалить слой|Delete layer
Начало, с|Start, s
Конец, с|End, s
Подъём, м|Rise, m
Ширина, м|Width, m
Поворот, °|Rotation, °
X, м|X, m
Y, м|Y, m
Высота Z, м|Height Z, m
Интервал, %|Spacing, %
Цвет|Colour
Нужно число больше нуля|A number above zero is required
Например: здесь медленнее, закат эффектнее|For example: slower here, a more dramatic sunset
Пометка на этой секунде|Note at this second
Новый|New
Файл одновременно изменили и вы, и агент.|You and the agent changed the file at the same time.
Взять с диска|Load from disk
Оставить мою|Keep mine
Название|Name
Секунд|Seconds
План из вида|Shot from view
Копия плана|Duplicate shot
Переставить план раньше|Move shot earlier
Переставить план позже|Move shot later
Снять замок с плана|Unlock the shot
Закрепить весь план|Lock the whole shot
Убрать план|Remove shot
Движение камеры|Camera movement
Камера и картинка|Camera and picture
Свет и цвет|Light and colour
Ромбик ставит ключ на этой секунде. Слой проявляется и гаснет плавно, за|The diamond adds a key at this second. A layer fades in and out over
с; длительность меняется в самом ключе.|s; change the duration in the key itself.
Плотность и скорость движения|Traffic density and speed
Движение на улицах|Street life
Заготовки на весь план|Whole-shot presets
Скопировать просьбу агенту|Copy the request for the agent
Просьба скопирована: вставьте её в чат|Request copied: paste it into the chat
Браузер не дал скопировать|The browser refused to copy
Файл ролика|Film file
Кадров в секунду|Frames per second
Проходов на кадр|Passes per frame
Затвор, °|Shutter, °
Затвор: от 0 до 360|Shutter: 0 to 360
Экспорт в браузере|Export in the browser
Музыка|Music
Без музыки|No music
Сценарий|Script
Снять|Render
Проверить|Check
Лист|Sheet
Название нового ролика|New film name
Новый ролик|New film
Создать|Create
Закреплён весь план|The whole shot is locked
Сначала превратите движение в точки|Turn the movement into points first
Последнюю точку убрать нельзя: камере надо где-то стоять|The last point cannot be removed: the camera has to stand somewhere
Камера прямо над целью: отойдите в сторону|The camera is right above the target: move aside
Пролёт короче секунды|The fly-through is shorter than a second
Длительность должна быть больше нуля|Duration must be above zero
Единственный план убрать нельзя|The only shot cannot be removed
В плане есть закреплённое|The shot has locked items
День → ночь|Day → night
Макет → реальность|Model → reality
Город вырастает|The city grows
Перевод фокуса|Focus pull
Пересвет в конце|Overexposure at the end
Для MP4 откройте карту в браузере с WebCodecs, например Comet или Chrome.|For MP4 open the map in a browser with WebCodecs, such as Comet or Chrome.
H.264 недоступен для этого размера. Выберите Full HD и 30 кадров/с.|H.264 is not available at this size. Choose Full HD and 30 fps.
Размер кадра изменился|The frame size changed
Карта уже снимает|The map is already recording
Карта не успела подготовить кадр за минуту|The map could not prepare a frame within a minute
Съёмка не начата|Recording has not started
Торговый центр|Shopping centre
Ледовая арена на 12 тысяч мест|12,000-seat ice arena
Малая арена «Алматы Арены»|Almaty Arena small hall
Православный собор|Orthodox cathedral
Алматы-2|Almaty-2
вокзал Алматы-2, аэровокзал, уйгурский театр, MEGA Park, ЖК «Арбат»|Almaty-2 station, air terminal, Uyghur theatre, MEGA Park, Arbat complex
Арбат|Arbat
Жибек Жолы от Абылай хана до Назарбаева: ЦУМ, фонтаны, знак «Жібек Жолы»|Zhibek Zholy from Abylai Khan to Nazarbayev: TSUM, fountains, Zhibek Zholy sign
Пешеходная Панфилова|Panfilov pedestrian street
от Кабанбай батыра до Арбата: скверы, фонтаны, метро «Алмалы»|from Kabanbai Batyr to Arbat: gardens, fountains, Almaly metro
ЦУМ, стеклянный корпус|TSUM, glass wing
Дом Сейдалина|Seidalin House
Школа № 54|School No. 54
Знак «Жібек Жолы»|Zhibek Zholy sign
Алматинский метрополитен|Almaty Metro
Академия искусств имени Жургенова|Zhurgenov Academy of Arts
Мавзолей Райымбек батыра|Raiymbek Batyr Mausoleum
Католический собор|Catholic cathedral
Музей Алматы, 1890-е|Almaty Museum, 1890s
Железнодорожный вокзал|Railway station
Памятник на вокзальной площади|Monument on the station square
Бывший аэровокзал|Former air terminal
Театр музыкальной комедии|Musical comedy theatre
Жилой комплекс|Residential complex
Гостиница и бизнес-центр|Hotel and business centre
Торговый дом|Department store
Технологический университет|Technological University
Театр, 1941 год|Theatre, 1941
Театр у сквера|Theatre by the garden
Концертный зал|Concert hall
Театр для детей|Children's theatre
Консерватория|Conservatory
Педагогический университет|Pedagogical University
Национальный банк|National Bank
Зал консерватории|Conservatory hall
Университет, бывший Дом правительства|University, former Government House
Мечеть на Пушкина|Mosque on Pushkin Street
Рынок|Market
Торговый центр на Арбате|Shopping centre on Arbat
Магазин|Shop
Круглые башни у озера|Round towers by the lake
Башня у озера|Tower by the lake
Озеро Сайран|Sayran Lake
набережные, пляжи, понтонные переходы и пергола после реконструкции|embankments, beaches, pontoon crossings and pergola after reconstruction
Сайран|Sayran
озеро Сайран, автовокзал, ADK, Grand Park, ЖК «Манхэттен» и «Кристалл»|Sayran Lake, bus station, ADK, Grand Park, Manhattan and Kristall complexes
Театр юного зрителя|Youth theatre
Междугородний автовокзал|Intercity bus station
Набережная озера Сайран|Sayran Lake embankment
Арт-объект|Art object
Вход в парк|Park entrance
Водозабор|Water intake
Спортивная зона|Sports area
Детская площадка|Playground
Абая|Abay
Театр Ауэзова, цирк, Центральный стадион, Almaty Towers|Auezov Theatre, circus, Central Stadium, Almaty Towers
Аль-Фараби, запад|Al-Farabi, west
MEGA, парк Первого Президента, «Мега Тауэр»|MEGA, First President's Park, Mega Tower
Молл, КазНУ, «Сункар», Нур-Мубарак|Mall, KazNU, Sunkar, Nur-Mubarak
Площадь Республики и Достык|Republic Square and Dostyk
Акимат, гостиница «Казахстан», Дворец Республики, музей|City hall, Hotel Kazakhstan, Palace of the Republic, museum
Тимирязева и Розыбакиева|Timiryazev and Rozybakiev
выставочный центр «Атакент», мечеть Байкен, ЖК «Тау Самал»|Atakent expo centre, Baiken Mosque, Tau Samal complex
Ботанический сад|Botanical Garden
Партер с фонтаном, оранжерея, японский сад, три входа|Parterre with fountain, greenhouse, Japanese garden, three entrances
Цирк с шатровой крышей|Circus with a tent roof
Стадион «Кайрата»|Kairat Stadium
Спортивная арена|Sports arena
Музей искусств|Museum of Arts
Круглый дворец у Абая|Round palace on Abay
Центр современной культуры|Centre for contemporary culture
Старая телевышка|Old TV tower
Бывший Политех|Former Polytechnic
Гостиница с атриумом|Hotel with an atrium
Круглая башня|Round tower
Деловой центр, бывший ТЦ|Business centre, formerly a mall
«Стеклянный город», 110 м|Glass City, 110 m
Самая высокая башня восточной половины|Tallest tower of the eastern half
Торговый центр после обновления 2026 года|Shopping centre after the 2026 refit
60 м, 42 кабины|60 m, 42 cabins
Два уровня у площади|Two levels by the square
Сцена и аллея у MEGA|Stage and alley by MEGA
Площадка и пергола за MEGA|Square and pergola behind MEGA
Фитнес-клуб у MEGA|Fitness club by MEGA
Восемь башен по 13 этажей|Eight 13-storey towers
Жилой комплекс у Розыбакиева|Residential complex on Rozybakiev
Гипермаркет на Радостовца|Hypermarket on Radostovets
Православный храм|Orthodox church
Круглая башня у развязки|Round tower by the interchange
Офисы, 16 этажей|Offices, 16 floors
Жилые башни, 25 этажей|Residential towers, 25 floors
Парк Первого Президента|First President's Park
Небоскрёб, 168 м|Skyscraper, 168 m
Ректорат, главная площадь|Rectorate, main square
Концертный зал кампуса|Campus concert hall
Вход в студгородок|Student campus entrance
Трамплины К-125 и К-95|K-125 and K-95 ski jumps
Трибуны у трамплинов|Stands by the ski jumps
Университет исламской культуры|University of Islamic Culture
Мечеть при университете|University mosque
Бутики и рестораны|Boutiques and restaurants
Главный корпус и два крыла|Main building and two wings
Стела с «Золотым воином», 28 м|Golden Man stele, 28 m
Подземный центр под площадью|Underground centre below the square
Дуга площади, восток|Square arc, east
Дуга площади, запад|Square arc, west
14 этажей у площади|14 floors by the square
Главный вход выставочного центра|Main entrance of the expo centre
Выставочный центр|Expo centre
ЖК «Шахристан»|Shakhristan complex
ЖК «Сезам»|Sezam complex
Двор ЖК «Шахристан»|Shakhristan courtyard
Северный вход ботсада|Botanical Garden north entrance
Западный вход ботсада|Botanical Garden west entrance
Южный вход ботсада|Botanical Garden south entrance
Оранжерея на реконструкции|Greenhouse under reconstruction
Пергола 118 м у прудов|118 m pergola by the ponds
Японский сад|Japanese garden
Гостиница «Казахстан»|Hotel Kazakhstan
Дворец Республики, площадь Абая, «Арман», Novotel|Palace of the Republic, Abay Square, Arman, Novotel
Аль-Фараби, восток|Al-Farabi, east
Театр Алматы, Музей искусств Алматы, Нурлы-Тау, Самал, Хан Тенгри|Almaty Theatre, Almaty Museum of Arts, Nurly-Tau, Samal, Khan Tengri
Кок-Тобе|Kok-Tobe
телебашня, парк на горе, канатная дорога|TV tower, hilltop park, cable car
Медеу|Medeu
Каток, плотина, канатная дорога|Ice rink, dam, cable car
Старый центр|Old centre
парк Панфилова, опера, Зелёный базар, Дом правительства|Panfilov Park, opera house, Green Bazaar, Government House
Шымбулак|Shymbulak
горнолыжная база, станции канаток, гостиница|ski resort, cable car stations, hotel
Склоны Шымбулака|Shymbulak slopes
трассы, Combi-1, ККД-4, ночное катание|pistes, Combi-1, KKD-4, night skiing
Талгарский перевал|Talgar Pass
3200 м: верхняя станция Combi-2, терраса, «Левый Талгар»|3200 m: Combi-2 top station, terrace, Left Talgar
Самал-1 и Dostyk Plaza|Samal-1 and Dostyk Plaza
Дворец школьников, Samal Towers, башни на Достыке|Schoolchildren's Palace, Samal Towers, towers on Dostyk
Самал-2|Samal-2
Жилой квартал у Аль-Фараби: 22 дома|Residential block on Al-Farabi: 22 buildings
Канатная дорога Кок-Тобе|Kok-Tobe cable car
Канатная дорога Медеу — Шымбулак|Medeu — Shymbulak cable car
ККД-4|KKD-4
Левый Талгар|Left Talgar
Бугельный подъёмник|Surface lift
Лента для новичков|Beginners' conveyor lift
Собор Малой станицы, 1871, и пещерный храм|Malaya Stanitsa cathedral, 1871, and cave church
Сцена балета и мюзиклов|Ballet and musical stage
Камень, алюминий и стекло|Stone, aluminium and glass
Трёхлучевая башня, 20 этажей|Three-winged tower, 20 floors
Бизнес-центр с круглой крышей|Business centre with a round roof
Бизнес-центр на Достыке|Business centre on Dostyk
Жилая башня у Достыка|Residential tower on Dostyk
24 кабины над обрывом|24 cabins over the drop
Канатная дорога от Дворца Республики|Cable car from the Palace of the Republic
Стеклянный барабан над городом|Glass drum above the city
Аттракцион на площади|Ride on the square
Горный спуск на санях|Mountain coaster
Гранитное яблоко|Granite apple
Бронзовая четвёрка на скамье|Bronze Beatles on a bench
Смотровая площадка|Viewpoint
У верхней станции|By the top station
Банкетный зал и терраса|Banquet hall and terrace
Четыре купола на гребне|Four domes on the ridge
Цоколь телебашни|TV tower base
Мечеть у подъёма на гору|Mosque at the foot of the hill
Гостиница у предгорий|Hotel in the foothills
Ледовая арена на 3 тысячи мест|3,000-seat ice arena
Плотина, 842 ступени|Dam, 842 steps
Башня у плотины|Tower by the dam
Гондола на Шымбулак|Gondola to Shymbulak
Парк 28 панфиловцев|Park of 28 Panfilov Guardsmen
Деревянный дом 1908 года|Wooden house of 1908
Вечный огонь|Eternal flame
Банный комплекс|Bathhouse
Гостиница на Гоголя|Hotel on Gogol Street
Дом тканей|Fabric House
Вход в парк Горького|Gorky Park entrance
Гостиница на Кабанбай батыра|Hotel on Kabanbai Batyr
25 этажей и золотая корона, 102 м|25 floors and a golden crown, 102 m
Концертный зал под кессонной кровлей|Concert hall under a coffered roof
На площади у Дворца Республики|On the square by the Palace of the Republic
Отсюда поднимаются на Кок-Тобе|The way up to Kok-Tobe starts here
Кинотеатр у Абая и Достык|Cinema at Abay and Dostyk
Отель у канатной дороги|Hotel by the cable car
Золотой купол и обсерватория|Golden dome and observatory
Шесть башен с ротондами|Six towers with rotundas
Дом дугой напротив Самала|Curved building facing Samal
Белый дом с голубыми балконами|White building with blue balconies
Офисы на Достыке|Offices on Dostyk
Бизнес-центр у Dostyk Plaza|Business centre by Dostyk Plaza
Башня-трилистник|Trefoil tower
Гостиница на Достыке|Hotel on Dostyk
Крытые корты в Самале|Indoor courts in Samal
Спортивный клуб армии|Army Sports Club
Молл на Самале|Mall in Samal
Синие купола и аркады|Blue domes and arcades
Каменные «сталактиты» под крышей|Stone stalactites under the roof
Стеклянный купол и складчатые опоры|Glass dome and folded supports
Белые рёбра фасада, два двора|White facade fins, two courtyards
Русский драматический театр|Russian Drama Theatre
Портал с аркой, архитектор Щусев|Arched portal, architect Shchusev
Отель на улице Курмангазы|Hotel on Kurmangazy Street
Две башни с куполами|Two domed towers
Приезд с Медеу|Arrival from Medeu
Гостиница у склона|Hotel by the slope
BigChefs, вид на склон|BigChefs, slope view
Талгарский перевал, 3200 м|Talgar Pass, 3200 m
Верхняя станция Combi-1|Combi-1 top station
Гостиница над облаками|Hotel above the clouds
Верхняя станция ККД-4|KKD-4 top station
Кресельный подъёмник|Chairlift
Круглый ресторан|Round restaurant
Площадь курорта|Resort square
Канатка на склон|Lift up the slope
Сруб у парковки|Log cabin by the car park
Иверско-Серафимовский монастырь|Iveron-Seraphim Convent
За городом|Outside the city
Аэропорт|Airport
терминалы Т2, Т1 и VIP, перрон, ангары|T2, T1 and VIP terminals, apron, hangars
Алматы-1|Almaty-1
вокзал Алматы-1 после реконструкции, торговые центры MART, армянская церковь|rebuilt Almaty-1 station, MART malls, Armenian church
Международный терминал|International terminal
Терминал внутренних рейсов|Domestic terminal
Воссозданный старый аэровокзал|Reconstructed old air terminal
Перрон с самолётами|Apron with aircraft
Авиаремонтный завод|Aircraft repair plant
Вокзал после реконструкции 2026 года|Station after the 2026 reconstruction
Армянская апостольская церковь|Armenian Apostolic Church
Управление воздушным движением|Air traffic control
Немецкий театр|German Theatre
Оси путей, станции и входы © участники OpenStreetMap|Track axes, stations and entrances © OpenStreetMap contributors
Райымбек батыра|Raiymbek Batyr
Жибек Жолы|Zhibek Zholy
Алмалы|Almaly
Абай|Abay
Байконур|Baikonur
Театр имени Мухтара Ауэзова|Mukhtar Auezov Theatre
Алатау|Alatau
Москва|Moscow
Сарыарка|Saryarka
Бауржан Момышулы|Bauyrzhan Momyshuly
Калкаман|Kalkaman
30 м, в одном из источников 35 м|30 m, one source says 35 m
55 м, часть источников пишет 78 м|55 m, some sources say 78 m
5 м до свода, до рельсов около 10,5 м|5 m to the vault, about 10.5 m to the rails
1 декабря 2011|1 December 2011
18 апреля 2015|18 April 2015
30 мая 2022|30 May 2022
1 декабря 2026|1 December 2026
Мечеть Байкен|Baiken Mosque
Театр Ауэзова|Auezov Theatre
Колоннада парка Первого Президента|Colonnade of the First President's Park
Телебашня Кок-Тобе|Kok-Tobe TV tower
Каток Медеу|Medeu ice rink
Вознесенский собор|Ascension Cathedral
Строящийся дом|Building under construction
Паркинг с площадкой на крыше|Car park with a rooftop court
Торговый центр на проспекте Серкебаева|Shopping centre on Serkebaev Avenue
Кафе на улице Мустафина|Café on Mustafin Street
Зал с тёмным фасадом|Hall with a dark facade
Производственный корпус|Industrial building
оценка|estimate
подтверждена источниками|confirmed by sources
сверено по снимку|checked against imagery
один источник|one source
А|A
Б|B
`;
export const EN=new Map(DICT.trim().split('\n').map(l=>l.split('|')));

const num=s=>s.replace(/(\d),(\d)/g,'$1.$2');
const UNIT={'м':'m','км':'km','м²':'m²','мин':'min','ч':'h','с':'s','мм в год':'mm per year','кадров/с':'fps','к/с':'fps','мм':'mm','м/с':'m/s'};
const STREET={'улица':'St','проспект':'Ave','микрорайон':'microdistrict'};

export const PATTERNS=[
  [/^Ромбик ставит ключ на этой секунде\. Слой проявляется и гаснет плавно, за (.+) с; длительность меняется в самом ключе\.$/,m=>`The diamond adds a key at this second. A layer fades in and out over ${num(m[1])} s; change the duration in the key itself.`],
  [/^([\d,.]+) \/ ([\d,.]+) с$/,m=>`${num(m[1])} / ${num(m[2])} s`],
  [/^(≈ )?([+−-]?[\d\s,.–]*\d) (м²|мм в год|м\/с|мм|мин|км|м|ч|с|кадров\/с|к\/с)$/,m=>(m[1]||'')+num(m[2])+' '+UNIT[m[3]]],
  [/^(\d+) ч (\d+) мин$/,m=>`${m[1]} h ${m[2]} min`],
  [/^(\d+) м над уровнем моря$/,m=>`${m[1]} m above sea level`],
  [/^(две, )?(\d+) × ([\d,.]+) м$/,m=>(m[1]?'two, ':'')+`${m[2]} × ${num(m[3])} m`],
  [/^на (.+)$/,(m,t)=>t(m[1])],
  [/^Солнце ([−\d,.-]+)° над горизонтом, азимут (\d+)°$/,m=>`Sun ${num(m[1])}° above the horizon, azimuth ${m[2]}°`],
  [/^День длится (\d+) ч (\d+) мин, полдень в (.+)$/,m=>`Day lasts ${m[1]} h ${m[2]} min, noon at ${m[3]}`],
  [/^Снимок: (\d+)% · Esc — отмена$/,m=>`Snapshot: ${m[1]}% · Esc to cancel`],
  [/^(.+): (.+)\. Скопировать$/,(m,t)=>`${t(m[1])}: ${m[2]}. Copy`],
  [/^Станция «(.+)»$/,(m,t)=>`${t(m[1])} station`],
  [/^Метро «(.+)»$/,(m,t)=>`${t(m[1])} metro station`],
  [/^Линия 1, станций: (\d+)$/,m=>`Line 1, ${m[1]} stations`],
  [/^Зданий: (.+)$/,m=>`Buildings: ${m[1]}`],
  [/^(.+) через (.+)$/,(m,t)=>`${t(m[1])} in ${t(m[2])}`],
  [/^Осталось (.+?), (.+)$/,(m,t)=>`${t(m[1])} left, ${t(m[2])}`],
  [/^от ([\d.,]+)( до ([\d.,]+))?( м)?$/,m=>`from ${m[1]}${m[3]?' to '+m[3]:''}${m[4]?' m':''}`],
  [/^до ([\d.,]+)( м)?$/,m=>`up to ${m[1]}${m[2]?' m':''}`],
  [/^глубина (.+)$/,(m,t)=>`depth ${t(m[1])}`],
  [/^(.+) и окрестности$/,(m,t)=>m[1].split(', ').map(d=>t(d+' район').replace(/ District$/,'')).join(', ')+' and surroundings'],
  [/^Включено (\d+) из (\d+)$/,m=>`${m[1]} of ${m[2]} on`],
  [/^Красный оседает, синий поднимается\. Относительно середины города, (.+)\. Различия меньше (.+) мм в год недостоверны\.$/,m=>`Red is sinking, blue is rising. Relative to the city median, ${m[1]}. Differences under ${num(m[2])} mm per year are not reliable.`],
  [/^Поставить ключ: (.+)$/,(m,t)=>`Add a key: ${t(m[1])}`],
  [/^Ключ: (.+)$/,(m,t)=>`Key: ${t(m[1])}`],
  [/^Удалить набор (.+)$/,(m,t)=>`Delete preset ${t(m[1])}`],
  [/^Вернуть (.+): вернуть по умолчанию$/,(m,t)=>`${t(m[1])}: reset to default`],
  [/^(.+): вернуть по умолчанию$/,(m,t)=>`${t(m[1])}: reset to default`],
  [/^Вернуть ([−\d].*)$/,(m,t)=>`Reset to ${t(m[1])}`],
  [/^(.+), число$/,(m,t)=>`${t(m[1])}, number`],
  [/^Набор «(.+)» сохранён\. Он вверху карточки, в разделе «Наборы»\.$/,(m,t)=>`Preset “${t(m[1])}” saved. It is at the top of the card, under Presets.`],
  [/^Набор «(.+)» останется только до перезагрузки: браузер не разрешил запись\.$/,(m,t)=>`Preset “${t(m[1])}” lasts until reload: the browser did not allow saving.`],
  [/^Слой: (.+)$/,(m,t)=>`Layer: ${t(m[1])}`],
  [/^Идёт запись: (.+) с\. Ведите карту мышью или тачпадом$/,m=>`Recording: ${m[1]} s. Move the map with the mouse or trackpad`],
  [/^Сохранено: (.+)$/,m=>`Saved: ${m[1]}`],
  [/^Не сохранено: (.+)$/,(m,t)=>`Not saved: ${t(m[1])}`],
  [/^Кадр (\d+) из (.+)$/,(m,t)=>`Frame ${m[1]} of ${t(m[2])}`],
  [/^(.+) · сохранено · (.+)$/,(m,t)=>`${t(m[1])} · saved · ${t(m[2])}`],
  [/^план (\d+)( — копия)?$/,m=>`shot ${m[1]}${m[2]?' — copy':''}`],
  [/^План (\d+) из (\d+)$/,m=>`Shot ${m[1]} of ${m[2]}`],
  [/^Точка камеры, (.+)$/,(m,t)=>`Camera point, ${t(m[1])}`],
  [/^Облёт цели: (.+)$/,(m,t)=>`Orbit target: ${t(m[1])}`],
  [/^3D-текст (\d+)$/,m=>`3D text ${m[1]}`],
  [/^Записать всё изменённое \((\d+)\)$/,m=>`Key all changes (${m[1]})`],
  [/^Пометка агенту на (.+) с$/,m=>`Note to the agent at ${num(m[1])} s`],
  [/^Экспорт MP4 · (.+) · (\d+) к\/с$/,m=>`Export MP4 · ${m[1]} · ${m[2]} fps`],
  [/^Скачать (.+)$/,m=>`Download ${m[1]}`],
  [/^Снять финал, около (.+)$/,(m,t)=>`Render final, about ${t(m[1])}`],
  [/^(.+), (конец|начало)$/,(m,t)=>`${t(m[1])}, ${m[2]==='конец'?'end':'start'}`],
  [/^(Жилой комплекс|Жилой дом|Жилой квартал|Учебный корпус|Жилая башня|Клубный дом), ([\d–]+) этаж(а|ей)?$/,(m,t)=>`${{'Жилой комплекс':'Residential complex','Жилой дом':'Apartment block','Жилой квартал':'Residential block','Учебный корпус':'Academic building','Жилая башня':'Residential tower','Клубный дом':'Club house'}[m[1]]}, ${m[2]} floors`],
  [/^Панельный дом, (\d+) этажей$/,m=>`Panel block, ${m[1]} floors`],
  [/^(Жилая башня|ЖК Nest Grand), корпус (\d+)$/,m=>`${m[1]==='Жилая башня'?'Residential tower':'Nest Grand'}, block ${m[2]}`],
  [/^(улица|проспект) (.+?), ([\dА-Яа-я/]+)((, (корпус|секция|блок) \d+)?)$/,m=>`${latin(m[2])} ${STREET[m[1]]}, ${latin(m[3])}${m[4].replace('корпус','bldg').replace('секция','section').replace('блок','block')}`],
  [/^([\d]+-й )?микрорайон(.*)$/,m=>`${m[1]?'Microdistrict '+parseInt(m[1]):'Microdistrict'}${latin(m[2])}`],
  [/^(Дом|Корпус) ([\d/]+[А-Я]?)$/,m=>`${m[1]==='Дом'?'House':'Building'} ${latin(m[2])}`],
  [/^Дом у(лицы)? (.+)$/,m=>'House near '+latin(m[2])],
  [/^Жилой дом у (улицы|проспекта) (.+)$/,m=>`Apartment block near ${latin(m[2])}`],
];
