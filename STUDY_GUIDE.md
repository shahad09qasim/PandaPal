# دليل StudyCat ومناقشة المشروع

## الفكرة وطريقة القراءة

StudyCat يساعد الطالبة على تقسيم وقت الدراسة إلى فترات تركيز واستراحة، ويضيف قطة تفاعلية ورسائل دعم ومشغّل موسيقى. ابدئي من main.py وشغّلي التطبيق، ثم تابعي ما يحدث عند ضغط Start. بعدها قارني قواعد الوقت في study_session.py بما يظهر في الشاشة.

## الملفات والكلاسات

| الملف | المسؤولية |
| --- | --- |
| main.py | ينشئ main نافذة Tkinter. يجمع App المؤقّت والإعدادات والقطة ولوحة المزاج. يحوّل أزرار الواجهة إلى أوامر على كائنات المشروع. save_error_log يحفظ خطأ التشغيل. |
| study_session.py | StudySession يبني خطة الفترات، ويخزن المرحلة والوقت المتبقي والوقت الإضافي وعدد الفترات المكتملة ووقت التركيز. |
| cat_base.py | BaseCat يدير الحالة ورقم الإطار، ويجدول tick بواسطة after. يستدعي draw عند الرسم. |
| cat_head.py | CatHead يرسم القطة بأشكال Canvas. draw يجمع الأذنين والعينين والفم والإضافات. move_head يحسب حركة الرأس من رقم الإطار. |
| cat_sprite.py | SpriteCat يحمل صور PNG بـ load_pictures، ويختار زمن الإطار حسب الحالة. draw يختار الصورة من القائمة باستخدام باقي القسمة. |
| cat_window.py | CatWindow ينشئ Toplevel شفافة على ويندوز. start_drag يسجل مكان بداية السحب وdo_drag يحرك النافذة. |
| ui_theme.py | يحتوي ألوان الواجهة وخطها. يحدد Card خلفية البطاقة ومسافاتها الداخلية، ويضبط configure_style شكل الأزرار حسب حالتها. |
| mood_panel.py | MoodPanel يرث من Frame ويربط أزرار المزاج وقائمة المقاطع. DashboardMusicPlayer يرث من MusicPlayer ويترك حفظ تفضيلات النسخة المكتبية لـ AppSettings. |
| catpal/mood_manager.py | MoodManager يتحقق من المزاج في set_mood، ويعطي الرد عبر get_response ويحدد متى يقترح الموسيقى. |
| catpal/music_player.py | MusicPlayer يهيّئ pygame.mixer، يحل مسار المقطع، ويشغّله أو يوقفه. نسخة CatPal الطرفية تستعمل JSON الخاص بها. |
| catpal/main.py | واجهة CatPal الطرفية الأصلية. choose_music وselect_music تديران اختيار الموسيقى من الطرفية. |
| app_settings.py | AppSettings يقرأ JSON ويستخدم قيم DEFAULTS للمفاتيح غير الموجودة. set يعدّل القيمة ويحفظها باستبدال الملف من نسخة مؤقتة. |
| app_paths.py | resource يحدد مكان الموارد أثناء التشغيل العادي أو داخل EXE. user_data_folder يحدد مكان الحفظ الدائم. find_art_folder يبحث عن الرسومات المخصصة. |
| animation.py | Animation كلاس الأنيميشن الأصلي من PandaPal. نقطة تشغيل StudyCat تستعمل BaseCat وفروعه. |
| selftest.py | يفحص وجود الأيقونة والموارد، وينشئ لوحة مزاج لاختبار تشغيل مقطع وصوت القطة معاً ويكتب النتيجة في selftest.txt. |
| study_journal.py | StudyJournal يخزّن المهام ووقت التركيز وعدد الجلسات بحسب التاريخ، ويحسب مجموع اليوم وآخر سبعة أيام. |
| journal_panel.py | JournalPanel يعرض قائمة المهام والملخّص ويبلّغ App عند إكمال مهمة. |
| tests/ | اختبارات أصلية للجلسة والمزاج والحفظ، واختبارات جديدة للإيقاف المؤقت والمدخلات وتكامل الواجهة والصوت. |

## من الزر إلى المؤقّت والقطة

- يقرأ App.start_plan الأرقام من حقول Entry. يحوّل StudySession.start المدّة إلى ثوانٍ، ثم يستعمل divmod لحساب عدد الفترات الكاملة وطول الفترة الأخيرة. يرفض القيم غير المحدودة والمدد التي تتحول إلى صفر ثانية.
- ينادي Tkinter الدالة count_down دورياً. تحسب advance_clock الثواني الحقيقية المنقضية باستخدام monotonic، ثم تمررها إلى tick. بهذه الطريقة، تأخير استدعاء الواجهة ما يضيّع الثواني الكاملة المنقضية.
- ينقل tick الحالة من studying إلى overtime عند نهاية التركيز، أو من resting إلى waiting عند نهاية الاستراحة. انتقال الحالة يشغّل تنبيه النظام. finish_block يؤكد انتهاء التركيز، وresume يبدأ الفترة التالية. toggle_pause يجمّد الثواني مع إبقاء الحالة الحالية.
- تقرأ update_screen الحالة والوقت وشريط التقدّم وعدد الفترات. تختار get_cat_state وضع القطة أثناء الخطة. في وضع الاستعداد يتحدد تعبير القطة من اختيار المزاج.
- أثناء الرسم يستدعي BaseCat.tick الدالة draw في الكائن الفعلي. CatHead يرسم مثلاً كتاباً عند الدراسة وكرة صوف عند اللعب وزفيراً عند النوم. SpriteCat يعرض الصور المخصصة ويعود إلى صورة بديلة إذا كانت إطارات إحدى الحالات ناقصة. رسمة الحزن والهدوء في النسخة الافتراضية مرسومة بـCanvas.

## المزاج والموسيقى والحفظ

عند اختيار Sad مثلاً، تستدعي MoodPanel.choose_mood الدالة set_mood ثم تعرض رسالة MoodManager. بعدها تنادي on_mood، وهي دالة أعطاها App للوحة عند إنشائها. هذا النوع من الدوال يسمى callback. بفضلها تُحدّث اللوحة نافذة القطة بدون أن تعرف تفاصيل المؤقّت.

يقرأ زر Play عنوان المقطع ومساره. يوقف اللوحة التشغيل السابق كي يكون فحص get_busy متعلقاً بالمحاولة الجديدة، ثم يشغّل MusicPlayer المقطع. بعد نجاح التشغيل يحفظ AppSettings المسار ويعرض اسم المقطع. Stop يوقفه، ومنزلق Volume يستعمل set_volume بنسبة من صفر إلى واحد. تقرأ poll_playback حالة المشغّل حتى يتحدث النص عند نهاية المقطع.

يحفظ JSON أرقام الخطة واختيار الاستراحة والمقطع والصوت. عند بداية التشغيل تُقرأ القيم وترجع للحقول. StudySession يقيس وقت التركيز. App يمرر فرق الثواني إلى StudyJournal، ويضيفه إلى مجموع اليوم وإلى المهمة المحددة عند بدء الجلسة. App يحفظ الأرقام دورياً، وكذلك عند إنهاء فترة أو الإيقاف المؤقت أو الإغلاق. Reset يصفر مؤقّت الجلسة الحالية، وتبقى إحصاءات التركيز محفوظة.

CatWindow يميّز النقرة عن السحب من حركة الفأرة بين الضغط والإفلات. إذا كانت نقرة، يستدعي App.pet_cat، وتستخدم MoodPanel.play_meow ملف OGG قصيراً على قناة مؤثرات منفصلة عن قناة الموسيقى. منزلق الصوت يضبط الاثنين.

## مفاهيم OOP من الكود

- **Encapsulation — التغليف.** يخزن MoodManager المزاج في __mood، ويتيح تغييره عن طريق set_mood بعد التحقق. StudySession يجمع قواعد الوقت في كلاس واحد، بينما بعض حقوله ظاهرة للواجهة للقراءة.
- **Inheritance — الوراثة.** CatHead وSpriteCat يرثان من BaseCat. يستعملان set_state والجدولة الأساسية، ويوفر كل واحد طريقة رسمه. MoodPanel يرث أدوات الحاوية من Tkinter.Frame.
- **Polymorphism — تعدد الأشكال.** يستعمل App الدوال start وset_state مع self.cat سواء كانت CatHead أو SpriteCat. وعند tick تنفّذ Python نسخة draw التابعة لنوع الكائن.
- **Abstraction — التجريد.** App يستعمل StudySession.start وtick بدون معرفة تفاصيل تقسيم الفترات. BaseCat يحدد واجهة draw المتوقعة من الفروع. التطبيق يعتمد هنا على اتفاق بين الكلاسات، بدون فرض Abstract Base Class بواسطة abc.

تسند JournalPanel موعداً اختيارياً وأولوية لكل مهمة عبر StudyJournal.update_details. يخزن الموعد بصيغة ISO ويحسَب الفرق بينه وبين تاريخ النظام عند عرض المهمة. undo_complete يزيل تاريخ الإكمال ويحافظ على الوقت الذي انحسب للمهمة. عند الإكمال، App يغيّر حالة القطة مؤقتاً إلى happy ويضيف نجمة متحركة. إعداد mute_effects يكتم المياو والمؤثرات الصوتية ويترك قناة الموسيقى بمستواها الحالي.

## التقنيات والتسليم

Python ينفّذ منطق التطبيق والكلاسات. Tkinter يرسم النافذتين والأزرار والـCanvas ويجدول الاستدعاءات. Pygame يدير مقاطع الصوت عبر mixer. JSON صيغة نصية لحفظ التفضيلات. PyInstaller يجمع البرنامج والموارد في EXE، ويستخرج ملفاته في مجلد مؤقت وقت التشغيل. خطوات التثبيت والاختبار والبناء في README.md.

## أسئلة متوقعة في المناقشة

| السؤال / Question | إجابة بالعربي | English answer |
| --- | --- | --- |
| ليش فصلتوا المؤقّت عن الواجهة؟ / Why separate the timer from the UI? | StudySession يحتوي حساب الوقت وقواعد الانتقال، لذلك أقدر أختبره بدون فتح نافذة. | StudySession holds timing rules and transitions, so it can be tested without opening a window. |
| وين استخدمتوا تعدد الأشكال؟ / Where is polymorphism used? | App يستعمل القطة بواجهة واحدة، وdraw يختار تنفيذ CatHead أو SpriteCat حسب نوع الكائن. | App uses the same cat interface. The object's type determines which draw implementation runs. |
| شلون العد يتعامل مع تأخر Tkinter؟ / How does the timer handle a late callback? | يحسب الثواني المنقضية من monotonic ويرسلها كلها إلى tick. | It measures elapsed whole seconds with monotonic and passes them to tick. |
| شنو يصير إذا انتهت مدة التركيز؟ / What happens at the end of focus time? | ينتقل المؤقّت إلى overtime ويحسب الوقت الإضافي إلى أن أضغط زر إنهاء الفترة. | The timer enters overtime until the user confirms the end of the block. |
| شلون تحفظون التفضيلات داخل EXE؟ / How are preferences saved with the EXE? | يكتب AppSettings ملف JSON داخل AppData، لأن موارد EXE تنفك في مجلد مؤقت. | AppSettings stores JSON in AppData because the executable extracts its bundled resources to a temporary directory. |
| شلون يعرف البرنامج أن الصوت بدا؟ / How does the app detect playback? | يتأكد من pygame.mixer.music.get_busy بعد محاولة التشغيل، ثم يعرض اسم المقطع. | It checks pygame.mixer.music.get_busy after the attempt, then shows the track title. |
| ليش التوقف المؤقت منفصل عن المرحلة؟ / Why is pause separate from the phase? | paused يجمّد الوقت مع الاحتفاظ بمرحلة الدراسة أو الاستراحة لاستئنافها مباشرة. | The paused flag freezes time while preserving the phase for resumption. |
