"""Traductions de l'interface."""
import locale

LANGUAGES = {
    "en": "English",
    "fr": "Français",
    "mg": "Malagasy",
    "es": "Español",
    "pt": "Português",
    "de": "Deutsch",
    "it": "Italiano",
    "ru": "Русский",
    "zh": "中文",
    "ja": "日本語",
}

T = {
    "en": {
        "subtitle": "Download videos, playlists and music in any quality",
        "url_placeholder": "Paste a video or playlist link…",
        "paste": "Paste", "analyze": "Analyze",
        "video": "Video", "audio": "Audio only",
        "quality": "Quality", "format": "Format",
        "items": "Playlist items", "items_hint": "e.g. 1-10,15 (empty = all)",
        "single": "This video only (ignore playlist)", "subtitles": "Subtitles",
        "folder": "Save to", "browse": "Browse", "open": "Open folder",
        "download": "Download", "cancel": "Cancel",
        "ready": "Ready", "analyzing": "Analyzing…",
        "playlist_info": "Playlist · {n} videos", "video_info": "Video · {d}",
        "downloading": "Downloading", "done": "Done ✓", "done_errors": "Done, some videos failed",
        "cancelled": "Cancelled", "error": "Error", "enter_url": "Please paste a link first.",
        "update_available": "Version {tag} is available. Update now?", "updating": "Updating…",
        "theme": "Theme", "system": "System", "light": "Light", "dark": "Dark",
        "language": "Language", "activity": "Activity", "saved_to": "Saved",
    },
    "fr": {
        "subtitle": "Téléchargez vidéos, playlists et musique dans toutes les qualités",
        "url_placeholder": "Collez le lien d'une vidéo ou d'une playlist…",
        "paste": "Coller", "analyze": "Analyser",
        "video": "Vidéo", "audio": "Audio seulement",
        "quality": "Qualité", "format": "Format",
        "items": "Éléments de la playlist", "items_hint": "ex. 1-10,15 (vide = tout)",
        "single": "Cette vidéo seulement (ignorer la playlist)", "subtitles": "Sous-titres",
        "folder": "Enregistrer dans", "browse": "Parcourir", "open": "Ouvrir le dossier",
        "download": "Télécharger", "cancel": "Annuler",
        "ready": "Prêt", "analyzing": "Analyse…",
        "playlist_info": "Playlist · {n} vidéos", "video_info": "Vidéo · {d}",
        "downloading": "Téléchargement", "done": "Terminé ✓", "done_errors": "Terminé, certaines vidéos ont échoué",
        "cancelled": "Annulé", "error": "Erreur", "enter_url": "Collez d'abord un lien.",
        "update_available": "La version {tag} est disponible. Mettre à jour maintenant ?", "updating": "Mise à jour…",
        "theme": "Thème", "system": "Système", "light": "Clair", "dark": "Sombre",
        "language": "Langue", "activity": "Activité", "saved_to": "Enregistré",
    },
    "mg": {
        "subtitle": "Ampidino video, playlist ary hira amin'ny kalitao rehetra",
        "url_placeholder": "Apetaho eto ny rohin'ny video na playlist…",
        "paste": "Apetaho", "analyze": "Jereo",
        "video": "Video", "audio": "Audio fotsiny",
        "quality": "Kalitao", "format": "Format",
        "items": "Video ao anaty playlist", "items_hint": "oh: 1-10,15 (foana = rehetra)",
        "single": "Ity video ity ihany (tsy ny playlist)", "subtitles": "Sous-titres",
        "folder": "Hametrahana", "browse": "Safidio", "open": "Sokafy ny dossier",
        "download": "Ampidino", "cancel": "Ajanony",
        "ready": "Vonona", "analyzing": "Mijery…",
        "playlist_info": "Playlist · video {n}", "video_info": "Video · {d}",
        "downloading": "Mampidina", "done": "Vita ✓", "done_errors": "Vita, nisy video tsy tafidina",
        "cancelled": "Najanona", "error": "Olana", "enter_url": "Apetaho aloha ny rohy.",
        "update_available": "Misy version vaovao {tag}. Havaozina izao ve?", "updating": "Manavao…",
        "theme": "Endrika", "system": "Système", "light": "Mazava", "dark": "Maizina",
        "language": "Fiteny", "activity": "Asa natao", "saved_to": "Voatahiry",
    },
    "es": {
        "subtitle": "Descarga vídeos, listas y música en cualquier calidad",
        "url_placeholder": "Pega el enlace de un vídeo o lista…",
        "paste": "Pegar", "analyze": "Analizar",
        "video": "Vídeo", "audio": "Solo audio",
        "quality": "Calidad", "format": "Formato",
        "items": "Elementos de la lista", "items_hint": "ej. 1-10,15 (vacío = todo)",
        "single": "Solo este vídeo (ignorar lista)", "subtitles": "Subtítulos",
        "folder": "Guardar en", "browse": "Examinar", "open": "Abrir carpeta",
        "download": "Descargar", "cancel": "Cancelar",
        "ready": "Listo", "analyzing": "Analizando…",
        "playlist_info": "Lista · {n} vídeos", "video_info": "Vídeo · {d}",
        "downloading": "Descargando", "done": "Completado ✓", "done_errors": "Completado, algunos vídeos fallaron",
        "cancelled": "Cancelado", "error": "Error", "enter_url": "Primero pega un enlace.",
        "update_available": "La versión {tag} está disponible. ¿Actualizar ahora?", "updating": "Actualizando…",
        "theme": "Tema", "system": "Sistema", "light": "Claro", "dark": "Oscuro",
        "language": "Idioma", "activity": "Actividad", "saved_to": "Guardado",
    },
    "pt": {
        "subtitle": "Baixe vídeos, playlists e músicas em qualquer qualidade",
        "url_placeholder": "Cole o link de um vídeo ou playlist…",
        "paste": "Colar", "analyze": "Analisar",
        "video": "Vídeo", "audio": "Somente áudio",
        "quality": "Qualidade", "format": "Formato",
        "items": "Itens da playlist", "items_hint": "ex. 1-10,15 (vazio = todos)",
        "single": "Somente este vídeo (ignorar playlist)", "subtitles": "Legendas",
        "folder": "Salvar em", "browse": "Procurar", "open": "Abrir pasta",
        "download": "Baixar", "cancel": "Cancelar",
        "ready": "Pronto", "analyzing": "Analisando…",
        "playlist_info": "Playlist · {n} vídeos", "video_info": "Vídeo · {d}",
        "downloading": "Baixando", "done": "Concluído ✓", "done_errors": "Concluído, alguns vídeos falharam",
        "cancelled": "Cancelado", "error": "Erro", "enter_url": "Cole um link primeiro.",
        "update_available": "A versão {tag} está disponível. Atualizar agora?", "updating": "Atualizando…",
        "theme": "Tema", "system": "Sistema", "light": "Claro", "dark": "Escuro",
        "language": "Idioma", "activity": "Atividade", "saved_to": "Salvo",
    },
    "de": {
        "subtitle": "Videos, Playlists und Musik in jeder Qualität herunterladen",
        "url_placeholder": "Link zu Video oder Playlist einfügen…",
        "paste": "Einfügen", "analyze": "Analysieren",
        "video": "Video", "audio": "Nur Audio",
        "quality": "Qualität", "format": "Format",
        "items": "Playlist-Einträge", "items_hint": "z. B. 1-10,15 (leer = alle)",
        "single": "Nur dieses Video (Playlist ignorieren)", "subtitles": "Untertitel",
        "folder": "Speichern in", "browse": "Durchsuchen", "open": "Ordner öffnen",
        "download": "Herunterladen", "cancel": "Abbrechen",
        "ready": "Bereit", "analyzing": "Analysiere…",
        "playlist_info": "Playlist · {n} Videos", "video_info": "Video · {d}",
        "downloading": "Lädt herunter", "done": "Fertig ✓", "done_errors": "Fertig, einige Videos fehlgeschlagen",
        "cancelled": "Abgebrochen", "error": "Fehler", "enter_url": "Bitte zuerst einen Link einfügen.",
        "update_available": "Version {tag} ist verfügbar. Jetzt aktualisieren?", "updating": "Aktualisiere…",
        "theme": "Design", "system": "System", "light": "Hell", "dark": "Dunkel",
        "language": "Sprache", "activity": "Aktivität", "saved_to": "Gespeichert",
    },
    "it": {
        "subtitle": "Scarica video, playlist e musica in qualsiasi qualità",
        "url_placeholder": "Incolla il link di un video o di una playlist…",
        "paste": "Incolla", "analyze": "Analizza",
        "video": "Video", "audio": "Solo audio",
        "quality": "Qualità", "format": "Formato",
        "items": "Elementi della playlist", "items_hint": "es. 1-10,15 (vuoto = tutti)",
        "single": "Solo questo video (ignora playlist)", "subtitles": "Sottotitoli",
        "folder": "Salva in", "browse": "Sfoglia", "open": "Apri cartella",
        "download": "Scarica", "cancel": "Annulla",
        "ready": "Pronto", "analyzing": "Analisi…",
        "playlist_info": "Playlist · {n} video", "video_info": "Video · {d}",
        "downloading": "Download in corso", "done": "Completato ✓", "done_errors": "Completato, alcuni video non riusciti",
        "cancelled": "Annullato", "error": "Errore", "enter_url": "Incolla prima un link.",
        "update_available": "È disponibile la versione {tag}. Aggiornare ora?", "updating": "Aggiornamento…",
        "theme": "Tema", "system": "Sistema", "light": "Chiaro", "dark": "Scuro",
        "language": "Lingua", "activity": "Attività", "saved_to": "Salvato",
    },
    "ru": {
        "subtitle": "Скачивайте видео, плейлисты и музыку в любом качестве",
        "url_placeholder": "Вставьте ссылку на видео или плейлист…",
        "paste": "Вставить", "analyze": "Анализ",
        "video": "Видео", "audio": "Только аудио",
        "quality": "Качество", "format": "Формат",
        "items": "Элементы плейлиста", "items_hint": "напр. 1-10,15 (пусто = все)",
        "single": "Только это видео (без плейлиста)", "subtitles": "Субтитры",
        "folder": "Сохранить в", "browse": "Обзор", "open": "Открыть папку",
        "download": "Скачать", "cancel": "Отмена",
        "ready": "Готово к работе", "analyzing": "Анализ…",
        "playlist_info": "Плейлист · видео: {n}", "video_info": "Видео · {d}",
        "downloading": "Загрузка", "done": "Готово ✓", "done_errors": "Готово, часть видео не скачалась",
        "cancelled": "Отменено", "error": "Ошибка", "enter_url": "Сначала вставьте ссылку.",
        "update_available": "Доступна версия {tag}. Обновить сейчас?", "updating": "Обновление…",
        "theme": "Тема", "system": "Системная", "light": "Светлая", "dark": "Тёмная",
        "language": "Язык", "activity": "Журнал", "saved_to": "Сохранено",
    },
    "zh": {
        "subtitle": "以任意画质下载视频、播放列表和音乐",
        "url_placeholder": "粘贴视频或播放列表链接…",
        "paste": "粘贴", "analyze": "解析",
        "video": "视频", "audio": "仅音频",
        "quality": "画质", "format": "格式",
        "items": "播放列表项目", "items_hint": "例如 1-10,15（留空 = 全部）",
        "single": "仅此视频（忽略播放列表）", "subtitles": "字幕",
        "folder": "保存到", "browse": "浏览", "open": "打开文件夹",
        "download": "下载", "cancel": "取消",
        "ready": "就绪", "analyzing": "正在解析…",
        "playlist_info": "播放列表 · {n} 个视频", "video_info": "视频 · {d}",
        "downloading": "正在下载", "done": "完成 ✓", "done_errors": "完成，部分视频失败",
        "cancelled": "已取消", "error": "错误", "enter_url": "请先粘贴链接。",
        "update_available": "新版本 {tag} 可用。现在更新吗？", "updating": "正在更新…",
        "theme": "主题", "system": "跟随系统", "light": "浅色", "dark": "深色",
        "language": "语言", "activity": "活动", "saved_to": "已保存",
    },
    "ja": {
        "subtitle": "動画・プレイリスト・音楽をあらゆる画質でダウンロード",
        "url_placeholder": "動画またはプレイリストのリンクを貼り付け…",
        "paste": "貼り付け", "analyze": "解析",
        "video": "動画", "audio": "音声のみ",
        "quality": "画質", "format": "形式",
        "items": "プレイリストの項目", "items_hint": "例: 1-10,15（空欄 = すべて）",
        "single": "この動画のみ（プレイリストを無視）", "subtitles": "字幕",
        "folder": "保存先", "browse": "参照", "open": "フォルダーを開く",
        "download": "ダウンロード", "cancel": "キャンセル",
        "ready": "準備完了", "analyzing": "解析中…",
        "playlist_info": "プレイリスト · {n} 本", "video_info": "動画 · {d}",
        "downloading": "ダウンロード中", "done": "完了 ✓", "done_errors": "完了（一部失敗）",
        "cancelled": "キャンセルしました", "error": "エラー", "enter_url": "先にリンクを貼り付けてください。",
        "update_available": "バージョン {tag} が利用可能です。今すぐ更新しますか？", "updating": "更新中…",
        "theme": "テーマ", "system": "システム", "light": "ライト", "dark": "ダーク",
        "language": "言語", "activity": "アクティビティ", "saved_to": "保存しました",
    },
}


def system_language() -> str:
    try:
        code = (locale.getlocale()[0] or locale.getdefaultlocale()[0] or "en").lower()
    except Exception:
        code = "en"
    for k in LANGUAGES:
        if code.startswith(k) or code.startswith({"fr": "french", "es": "spanish", "pt": "portuguese",
                                                   "de": "german", "it": "italian", "ru": "russian",
                                                   "zh": "chinese", "ja": "japanese", "mg": "malagasy"}.get(k, "~")):
            return k
    return "en"


class Translator:
    def __init__(self, lang: str):
        self.lang = lang if lang in T else "en"

    def __call__(self, key: str, **kw) -> str:
        s = T[self.lang].get(key) or T["en"].get(key, key)
        return s.format(**kw) if kw else s


# Clés ajoutées pour l'interface web
_EXTRA = {
    "en": {"downloads": "Downloads", "clear": "Clear finished", "queued": "Waiting", "empty": "No downloads yet. Paste a link above to start.", "item": "Video", "install": "Install app", "partial": "Done (some failed)"},
    "fr": {"downloads": "Téléchargements", "clear": "Effacer les terminés", "queued": "En attente", "empty": "Aucun téléchargement. Collez un lien ci-dessus pour commencer.", "item": "Vidéo", "install": "Installer l'app", "partial": "Terminé (certains ont échoué)"},
    "mg": {"downloads": "Fampidinana", "clear": "Fafao ny vita", "queued": "Miandry", "empty": "Mbola tsy misy. Apetaho eo ambony ny rohy hanombohana.", "item": "Video", "install": "Apetraho ny app", "partial": "Vita (nisy tsy tafidina)"},
    "es": {"downloads": "Descargas", "clear": "Borrar terminadas", "queued": "En espera", "empty": "Aún no hay descargas. Pega un enlace arriba para empezar.", "item": "Vídeo", "install": "Instalar app", "partial": "Completado (algunos fallaron)"},
    "pt": {"downloads": "Downloads", "clear": "Limpar concluídos", "queued": "Aguardando", "empty": "Nenhum download ainda. Cole um link acima para começar.", "item": "Vídeo", "install": "Instalar app", "partial": "Concluído (alguns falharam)"},
    "de": {"downloads": "Downloads", "clear": "Fertige entfernen", "queued": "Wartet", "empty": "Noch keine Downloads. Füge oben einen Link ein.", "item": "Video", "install": "App installieren", "partial": "Fertig (einige fehlgeschlagen)"},
    "it": {"downloads": "Download", "clear": "Rimuovi completati", "queued": "In attesa", "empty": "Nessun download. Incolla un link sopra per iniziare.", "item": "Video", "install": "Installa app", "partial": "Completato (alcuni non riusciti)"},
    "ru": {"downloads": "Загрузки", "clear": "Убрать завершённые", "queued": "В очереди", "empty": "Загрузок пока нет. Вставьте ссылку выше.", "item": "Видео", "install": "Установить", "partial": "Готово (часть с ошибками)"},
    "zh": {"downloads": "下载", "clear": "清除已完成", "queued": "等待中", "empty": "暂无下载。在上方粘贴链接即可开始。", "item": "视频", "install": "安装应用", "partial": "完成（部分失败）"},
    "ja": {"downloads": "ダウンロード", "clear": "完了を消去", "queued": "待機中", "empty": "まだダウンロードはありません。上にリンクを貼り付けてください。", "item": "動画", "install": "アプリをインストール", "partial": "完了（一部失敗）"},
}
for _k, _v in _EXTRA.items():
    T[_k].update(_v)

# Sélection des vidéos (playlist / chaîne)
_PICK = {
    "en": {"sel_title": "Choose videos", "sel_all": "All", "sel_none": "None", "sel_invert": "Invert", "sel_first": "First", "sel_last": "Last", "sel_range": "From", "apply": "OK", "sel_search": "Search in titles…", "sort_index": "Playlist order", "sort_title": "Title A→Z", "sort_short": "Shortest first", "sort_long": "Longest first", "load_more": "Load 100 more", "load_all": "Load all", "sel_count": "{n} selected", "sel_everything": "All selected", "sel_loaded": "{n} loaded of {total}", "sel_none_error": "Select at least one video."},
    "fr": {"sel_title": "Choisir les vidéos", "sel_all": "Tout", "sel_none": "Aucun", "sel_invert": "Inverser", "sel_first": "Les premiers", "sel_last": "Les derniers", "sel_range": "De", "apply": "OK", "sel_search": "Rechercher dans les titres…", "sort_index": "Ordre de la playlist", "sort_title": "Titre A→Z", "sort_short": "Plus courtes d'abord", "sort_long": "Plus longues d'abord", "load_more": "Charger 100 de plus", "load_all": "Tout charger", "sel_count": "{n} sélectionnée(s)", "sel_everything": "Tout est sélectionné", "sel_loaded": "{n} chargées sur {total}", "sel_none_error": "Sélectionnez au moins une vidéo."},
    "mg": {"sel_title": "Safidio ny video", "sel_all": "Rehetra", "sel_none": "Tsy misy", "sel_invert": "Avadiho", "sel_first": "Voalohany", "sel_last": "Farany", "sel_range": "Manomboka", "apply": "OK", "sel_search": "Hitady amin'ny lohateny…", "sort_index": "Filaharan'ny playlist", "sort_title": "Lohateny A→Z", "sort_short": "Fohy indrindra aloha", "sort_long": "Lava indrindra aloha", "load_more": "Asehoy 100 hafa", "load_all": "Asehoy daholo", "sel_count": "{n} voafidy", "sel_everything": "Voafidy daholo", "sel_loaded": "{n} hita amin'ny {total}", "sel_none_error": "Misafidiana video iray farafahakeliny."},
    "es": {"sel_title": "Elegir vídeos", "sel_all": "Todos", "sel_none": "Ninguno", "sel_invert": "Invertir", "sel_first": "Primeros", "sel_last": "Últimos", "sel_range": "De", "apply": "OK", "sel_search": "Buscar en títulos…", "sort_index": "Orden de la lista", "sort_title": "Título A→Z", "sort_short": "Más cortos primero", "sort_long": "Más largos primero", "load_more": "Cargar 100 más", "load_all": "Cargar todo", "sel_count": "{n} seleccionados", "sel_everything": "Todo seleccionado", "sel_loaded": "{n} cargados de {total}", "sel_none_error": "Selecciona al menos un vídeo."},
    "pt": {"sel_title": "Escolher vídeos", "sel_all": "Todos", "sel_none": "Nenhum", "sel_invert": "Inverter", "sel_first": "Primeiros", "sel_last": "Últimos", "sel_range": "De", "apply": "OK", "sel_search": "Pesquisar nos títulos…", "sort_index": "Ordem da playlist", "sort_title": "Título A→Z", "sort_short": "Mais curtos primeiro", "sort_long": "Mais longos primeiro", "load_more": "Carregar mais 100", "load_all": "Carregar tudo", "sel_count": "{n} selecionados", "sel_everything": "Tudo selecionado", "sel_loaded": "{n} carregados de {total}", "sel_none_error": "Selecione pelo menos um vídeo."},
    "de": {"sel_title": "Videos auswählen", "sel_all": "Alle", "sel_none": "Keine", "sel_invert": "Umkehren", "sel_first": "Erste", "sel_last": "Letzte", "sel_range": "Von", "apply": "OK", "sel_search": "In Titeln suchen…", "sort_index": "Playlist-Reihenfolge", "sort_title": "Titel A→Z", "sort_short": "Kürzeste zuerst", "sort_long": "Längste zuerst", "load_more": "100 weitere laden", "load_all": "Alle laden", "sel_count": "{n} ausgewählt", "sel_everything": "Alles ausgewählt", "sel_loaded": "{n} von {total} geladen", "sel_none_error": "Wähle mindestens ein Video aus."},
    "it": {"sel_title": "Scegli i video", "sel_all": "Tutti", "sel_none": "Nessuno", "sel_invert": "Inverti", "sel_first": "Primi", "sel_last": "Ultimi", "sel_range": "Da", "apply": "OK", "sel_search": "Cerca nei titoli…", "sort_index": "Ordine playlist", "sort_title": "Titolo A→Z", "sort_short": "Più brevi prima", "sort_long": "Più lunghi prima", "load_more": "Carica altri 100", "load_all": "Carica tutto", "sel_count": "{n} selezionati", "sel_everything": "Tutto selezionato", "sel_loaded": "{n} caricati su {total}", "sel_none_error": "Seleziona almeno un video."},
    "ru": {"sel_title": "Выбор видео", "sel_all": "Все", "sel_none": "Ничего", "sel_invert": "Инвертировать", "sel_first": "Первые", "sel_last": "Последние", "sel_range": "С", "apply": "OK", "sel_search": "Поиск по названию…", "sort_index": "Порядок плейлиста", "sort_title": "Название А→Я", "sort_short": "Сначала короткие", "sort_long": "Сначала длинные", "load_more": "Ещё 100", "load_all": "Загрузить все", "sel_count": "Выбрано: {n}", "sel_everything": "Выбрано всё", "sel_loaded": "Загружено {n} из {total}", "sel_none_error": "Выберите хотя бы одно видео."},
    "zh": {"sel_title": "选择视频", "sel_all": "全选", "sel_none": "全不选", "sel_invert": "反选", "sel_first": "前", "sel_last": "后", "sel_range": "从", "apply": "确定", "sel_search": "搜索标题…", "sort_index": "列表顺序", "sort_title": "标题 A→Z", "sort_short": "最短优先", "sort_long": "最长优先", "load_more": "再加载 100 个", "load_all": "全部加载", "sel_count": "已选 {n} 个", "sel_everything": "已全选", "sel_loaded": "已加载 {n} / {total}", "sel_none_error": "请至少选择一个视频。"},
    "ja": {"sel_title": "動画を選択", "sel_all": "すべて", "sel_none": "なし", "sel_invert": "反転", "sel_first": "最初の", "sel_last": "最後の", "sel_range": "範囲", "apply": "OK", "sel_search": "タイトルを検索…", "sort_index": "プレイリスト順", "sort_title": "タイトル順", "sort_short": "短い順", "sort_long": "長い順", "load_more": "さらに100件", "load_all": "すべて読み込む", "sel_count": "{n} 件選択", "sel_everything": "すべて選択中", "sel_loaded": "{n} / {total} 件読み込み済み", "sel_none_error": "動画を1つ以上選択してください。"},
}
for _k, _v in _PICK.items():
    T[_k].update(_v)

_URLMSG = {
    "en": "This is not a link. Paste the address of a video or playlist (https://…).",
    "fr": "Ce n'est pas un lien. Collez l'adresse d'une vidéo ou d'une playlist (https://…).",
    "mg": "Tsy rohy io. Apetaho ny adiresin'ny video na playlist (https://…).",
    "es": "Esto no es un enlace. Pega la dirección de un vídeo o lista (https://…).",
    "pt": "Isto não é um link. Cole o endereço de um vídeo ou playlist (https://…).",
    "de": "Das ist kein Link. Füge die Adresse eines Videos oder einer Playlist ein (https://…).",
    "it": "Questo non è un link. Incolla l'indirizzo di un video o di una playlist (https://…).",
    "ru": "Это не ссылка. Вставьте адрес видео или плейлиста (https://…).",
    "zh": "这不是链接。请粘贴视频或播放列表的地址（https://…）。",
    "ja": "リンクではありません。動画またはプレイリストのアドレス（https://…）を貼り付けてください。",
}
for _k, _v in _URLMSG.items():
    T[_k]["not_url"] = _v

# Vidéos en échec : liste + raisons
_FAIL = {
    "en": {"fail_count": "{n} video(s) not downloaded", "show": "Show", "hide": "Hide", "retry": "Retry", "retried": "retried",
           "r_private": "Private video", "r_unavailable": "Deleted / unavailable", "r_age": "Age-restricted (sign-in needed)", "r_bot": "Blocked by YouTube — retry later",
           "r_copyright": "Blocked (copyright)", "r_geo": "Not available in your country", "r_members": "Members only", "r_upcoming": "Not released yet", "r_network": "Network problem — retry", "r_other": "Error"},
    "fr": {"fail_count": "{n} vidéo(s) non téléchargée(s)", "show": "Voir", "hide": "Masquer", "retry": "Réessayer", "retried": "relancée",
           "r_private": "Vidéo privée", "r_unavailable": "Supprimée / indisponible", "r_age": "Restriction d'âge (connexion requise)", "r_bot": "Bloquée par YouTube — réessayer plus tard",
           "r_copyright": "Bloquée (droits d'auteur)", "r_geo": "Non disponible dans votre pays", "r_members": "Réservée aux membres", "r_upcoming": "Pas encore publiée", "r_network": "Problème réseau — réessayer", "r_other": "Erreur"},
    "mg": {"fail_count": "Video {n} tsy tafidina", "show": "Jereo", "hide": "Afeno", "retry": "Avereno", "retried": "naverina",
           "r_private": "Video privée (miafina)", "r_unavailable": "Voafafa / tsy misy intsony", "r_age": "Voafetra taona (mila miditra)", "r_bot": "Nosakanan'ny YouTube — avereno any aoriana",
           "r_copyright": "Voasakana (zon'ny mpamorona)", "r_geo": "Tsy azo jerena eto amin'ny firenena", "r_members": "Ho an'ny mpikambana ihany", "r_upcoming": "Mbola tsy navoaka", "r_network": "Olana internet — avereno", "r_other": "Olana"},
    "es": {"fail_count": "{n} vídeo(s) sin descargar", "show": "Ver", "hide": "Ocultar", "retry": "Reintentar", "retried": "reintentado",
           "r_private": "Vídeo privado", "r_unavailable": "Eliminado / no disponible", "r_age": "Restricción de edad (requiere sesión)", "r_bot": "Bloqueado por YouTube — reintenta más tarde",
           "r_copyright": "Bloqueado (derechos de autor)", "r_geo": "No disponible en tu país", "r_members": "Solo miembros", "r_upcoming": "Aún no publicado", "r_network": "Problema de red — reintenta", "r_other": "Error"},
    "pt": {"fail_count": "{n} vídeo(s) não baixado(s)", "show": "Ver", "hide": "Ocultar", "retry": "Tentar de novo", "retried": "reenviado",
           "r_private": "Vídeo privado", "r_unavailable": "Removido / indisponível", "r_age": "Restrição de idade (login necessário)", "r_bot": "Bloqueado pelo YouTube — tente mais tarde",
           "r_copyright": "Bloqueado (direitos autorais)", "r_geo": "Indisponível no seu país", "r_members": "Só para membros", "r_upcoming": "Ainda não publicado", "r_network": "Problema de rede — tente de novo", "r_other": "Erro"},
    "de": {"fail_count": "{n} Video(s) nicht geladen", "show": "Anzeigen", "hide": "Ausblenden", "retry": "Erneut versuchen", "retried": "erneut gestartet",
           "r_private": "Privates Video", "r_unavailable": "Gelöscht / nicht verfügbar", "r_age": "Altersbeschränkt (Anmeldung nötig)", "r_bot": "Von YouTube blockiert — später erneut",
           "r_copyright": "Gesperrt (Urheberrecht)", "r_geo": "In deinem Land nicht verfügbar", "r_members": "Nur für Mitglieder", "r_upcoming": "Noch nicht veröffentlicht", "r_network": "Netzwerkproblem — erneut versuchen", "r_other": "Fehler"},
    "it": {"fail_count": "{n} video non scaricati", "show": "Mostra", "hide": "Nascondi", "retry": "Riprova", "retried": "riavviato",
           "r_private": "Video privato", "r_unavailable": "Rimosso / non disponibile", "r_age": "Limite d'età (accesso richiesto)", "r_bot": "Bloccato da YouTube — riprova più tardi",
           "r_copyright": "Bloccato (copyright)", "r_geo": "Non disponibile nel tuo paese", "r_members": "Solo membri", "r_upcoming": "Non ancora pubblicato", "r_network": "Problema di rete — riprova", "r_other": "Errore"},
    "ru": {"fail_count": "Не скачано видео: {n}", "show": "Показать", "hide": "Скрыть", "retry": "Повторить", "retried": "перезапущено",
           "r_private": "Приватное видео", "r_unavailable": "Удалено / недоступно", "r_age": "Ограничение по возрасту (нужен вход)", "r_bot": "Заблокировано YouTube — повторите позже",
           "r_copyright": "Заблокировано (авторские права)", "r_geo": "Недоступно в вашей стране", "r_members": "Только для спонсоров", "r_upcoming": "Ещё не вышло", "r_network": "Проблема сети — повторите", "r_other": "Ошибка"},
    "zh": {"fail_count": "{n} 个视频未下载", "show": "查看", "hide": "隐藏", "retry": "重试", "retried": "已重试",
           "r_private": "私享视频", "r_unavailable": "已删除 / 不可用", "r_age": "年龄限制（需登录）", "r_bot": "被 YouTube 拦截——稍后重试",
           "r_copyright": "版权屏蔽", "r_geo": "您所在国家/地区不可用", "r_members": "仅限会员", "r_upcoming": "尚未发布", "r_network": "网络问题——请重试", "r_other": "错误"},
    "ja": {"fail_count": "{n} 件の動画をダウンロードできませんでした", "show": "表示", "hide": "隠す", "retry": "再試行", "retried": "再試行済み",
           "r_private": "非公開動画", "r_unavailable": "削除済み / 利用不可", "r_age": "年齢制限（ログインが必要）", "r_bot": "YouTube にブロックされました — 後で再試行",
           "r_copyright": "ブロック（著作権）", "r_geo": "お住まいの国では利用不可", "r_members": "メンバー限定", "r_upcoming": "未公開", "r_network": "ネットワークの問題 — 再試行", "r_other": "エラー"},
}
for _k, _v in _FAIL.items():
    T[_k].update(_v)

# Accès depuis Internet
_REMOTE = {
    "en": {"remote_title": "Access from the Internet", "remote_desc": "Open this link on any phone or computer, then enter the code. Keep the code private.", "link": "Link", "code": "Code", "copy": "Copy", "copied": "Copied ✓", "save_device": "Save to this device", "files_n": "Files ({n})"},
    "fr": {"remote_title": "Accès depuis Internet", "remote_desc": "Ouvrez ce lien sur n'importe quel téléphone ou ordinateur, puis entrez le code. Gardez le code pour vous.", "link": "Lien", "code": "Code", "copy": "Copier", "copied": "Copié ✓", "save_device": "Enregistrer sur cet appareil", "files_n": "Fichiers ({n})"},
    "mg": {"remote_title": "Fidirana avy amin'ny internet", "remote_desc": "Sokafy amin'ny téléphone na ordinateur rehetra ity rohy ity, dia ampidiro ny code. Aza zaraina amin'ny hafa ny code.", "link": "Rohy", "code": "Code", "copy": "Adikao", "copied": "Voadika ✓", "save_device": "Tehirizo amin'ity fitaovana ity", "files_n": "Fichier ({n})"},
    "es": {"remote_title": "Acceso desde Internet", "remote_desc": "Abre este enlace en cualquier teléfono u ordenador e introduce el código. No compartas el código.", "link": "Enlace", "code": "Código", "copy": "Copiar", "copied": "Copiado ✓", "save_device": "Guardar en este dispositivo", "files_n": "Archivos ({n})"},
    "pt": {"remote_title": "Acesso pela Internet", "remote_desc": "Abra este link em qualquer telemóvel ou computador e digite o código. Não partilhe o código.", "link": "Link", "code": "Código", "copy": "Copiar", "copied": "Copiado ✓", "save_device": "Salvar neste dispositivo", "files_n": "Arquivos ({n})"},
    "de": {"remote_title": "Zugriff über das Internet", "remote_desc": "Öffne diesen Link auf jedem Handy oder Computer und gib den Code ein. Halte den Code geheim.", "link": "Link", "code": "Code", "copy": "Kopieren", "copied": "Kopiert ✓", "save_device": "Auf diesem Gerät speichern", "files_n": "Dateien ({n})"},
    "it": {"remote_title": "Accesso da Internet", "remote_desc": "Apri questo link su qualsiasi telefono o computer, poi inserisci il codice. Non condividere il codice.", "link": "Link", "code": "Codice", "copy": "Copia", "copied": "Copiato ✓", "save_device": "Salva su questo dispositivo", "files_n": "File ({n})"},
    "ru": {"remote_title": "Доступ через Интернет", "remote_desc": "Откройте эту ссылку на любом телефоне или компьютере и введите код. Никому не сообщайте код.", "link": "Ссылка", "code": "Код", "copy": "Копировать", "copied": "Скопировано ✓", "save_device": "Сохранить на это устройство", "files_n": "Файлы ({n})"},
    "zh": {"remote_title": "通过互联网访问", "remote_desc": "在任意手机或电脑上打开此链接，然后输入代码。请勿泄露代码。", "link": "链接", "code": "代码", "copy": "复制", "copied": "已复制 ✓", "save_device": "保存到此设备", "files_n": "文件（{n}）"},
    "ja": {"remote_title": "インターネットからのアクセス", "remote_desc": "このリンクを任意のスマホやPCで開き、コードを入力してください。コードは他人に教えないでください。", "link": "リンク", "code": "コード", "copy": "コピー", "copied": "コピーしました ✓", "save_device": "この端末に保存", "files_n": "ファイル（{n}）"},
}
for _k, _v in _REMOTE.items():
    T[_k].update(_v)

# Comptes utilisateurs (accès depuis Internet)
_ACC = {
    "en": {"remote_desc": "Open this link on any phone or computer and sign in with an account below.", "accounts": "Accounts", "username": "Username", "password": "Password (6+ characters)", "create": "Create account", "delete": "Delete", "no_accounts": "No account yet — create one to use the link.", "account_created": "Account \"{name}\" created.", "bad_username": "Username: 3 to 32 letters, digits, . _ -", "bad_password": "Password: at least 6 characters.", "confirm_delete": "Delete the account \"{name}\"?"},
    "fr": {"remote_desc": "Ouvrez ce lien sur n'importe quel téléphone ou ordinateur et connectez-vous avec un compte ci-dessous.", "accounts": "Comptes", "username": "Nom d'utilisateur", "password": "Mot de passe (6 caractères min.)", "create": "Créer le compte", "delete": "Supprimer", "no_accounts": "Aucun compte — créez-en un pour utiliser le lien.", "account_created": "Compte « {name} » créé.", "bad_username": "Nom : 3 à 32 lettres, chiffres, . _ -", "bad_password": "Mot de passe : au moins 6 caractères.", "confirm_delete": "Supprimer le compte « {name} » ?"},
    "mg": {"remote_desc": "Sokafy amin'ny téléphone na ordinateur rehetra ity rohy ity, dia midira amin'ny compte iray etsy ambany.", "accounts": "Compte", "username": "Anarana (utilisateur)", "password": "Tenimiafina (6 farafahakeliny)", "create": "Mamorona compte", "delete": "Fafao", "no_accounts": "Tsy mbola misy compte — mamorona iray hampiasana ilay rohy.", "account_created": "Voaforona ny compte « {name} ».", "bad_username": "Anarana: litera, isa, . _ - (3 hatramin'ny 32)", "bad_password": "Tenimiafina: 6 farafahakeliny.", "confirm_delete": "Hofafana ve ny compte « {name} » ?"},
    "es": {"remote_desc": "Abre este enlace en cualquier teléfono u ordenador e inicia sesión con una cuenta de abajo.", "accounts": "Cuentas", "username": "Usuario", "password": "Contraseña (mín. 6)", "create": "Crear cuenta", "delete": "Eliminar", "no_accounts": "Aún no hay cuentas — crea una para usar el enlace.", "account_created": "Cuenta «{name}» creada.", "bad_username": "Usuario: 3 a 32 letras, números, . _ -", "bad_password": "Contraseña: al menos 6 caracteres.", "confirm_delete": "¿Eliminar la cuenta «{name}»?"},
    "pt": {"remote_desc": "Abra este link em qualquer telemóvel ou computador e entre com uma conta abaixo.", "accounts": "Contas", "username": "Utilizador", "password": "Senha (mín. 6)", "create": "Criar conta", "delete": "Excluir", "no_accounts": "Nenhuma conta — crie uma para usar o link.", "account_created": "Conta «{name}» criada.", "bad_username": "Utilizador: 3 a 32 letras, números, . _ -", "bad_password": "Senha: pelo menos 6 caracteres.", "confirm_delete": "Excluir a conta «{name}»?"},
    "de": {"remote_desc": "Öffne diesen Link auf jedem Handy oder Computer und melde dich mit einem Konto unten an.", "accounts": "Konten", "username": "Benutzername", "password": "Passwort (mind. 6)", "create": "Konto erstellen", "delete": "Löschen", "no_accounts": "Noch kein Konto — erstelle eins, um den Link zu nutzen.", "account_created": "Konto „{name}“ erstellt.", "bad_username": "Name: 3–32 Buchstaben, Ziffern, . _ -", "bad_password": "Passwort: mindestens 6 Zeichen.", "confirm_delete": "Konto „{name}“ löschen?"},
    "it": {"remote_desc": "Apri questo link su qualsiasi telefono o computer e accedi con un account qui sotto.", "accounts": "Account", "username": "Nome utente", "password": "Password (min. 6)", "create": "Crea account", "delete": "Elimina", "no_accounts": "Nessun account — creane uno per usare il link.", "account_created": "Account «{name}» creato.", "bad_username": "Nome: 3–32 lettere, cifre, . _ -", "bad_password": "Password: almeno 6 caratteri.", "confirm_delete": "Eliminare l'account «{name}»?"},
    "ru": {"remote_desc": "Откройте ссылку на любом телефоне или компьютере и войдите с учётной записью ниже.", "accounts": "Учётные записи", "username": "Имя пользователя", "password": "Пароль (от 6 символов)", "create": "Создать", "delete": "Удалить", "no_accounts": "Учётных записей нет — создайте, чтобы пользоваться ссылкой.", "account_created": "Учётная запись «{name}» создана.", "bad_username": "Имя: 3–32 латинские буквы, цифры, . _ -", "bad_password": "Пароль: не менее 6 символов.", "confirm_delete": "Удалить учётную запись «{name}»?"},
    "zh": {"remote_desc": "在任意手机或电脑上打开此链接，并用下方的账户登录。", "accounts": "账户", "username": "用户名", "password": "密码（至少 6 位）", "create": "创建账户", "delete": "删除", "no_accounts": "还没有账户——创建一个即可使用链接。", "account_created": "账户「{name}」已创建。", "bad_username": "用户名：3–32 位字母、数字或 . _ -", "bad_password": "密码至少 6 位。", "confirm_delete": "删除账户「{name}」？"},
    "ja": {"remote_desc": "このリンクを任意のスマホやPCで開き、下のアカウントでログインしてください。", "accounts": "アカウント", "username": "ユーザー名", "password": "パスワード（6文字以上）", "create": "アカウント作成", "delete": "削除", "no_accounts": "アカウントがありません — 作成するとリンクを使えます。", "account_created": "アカウント「{name}」を作成しました。", "bad_username": "ユーザー名：英数字と . _ - で3〜32文字", "bad_password": "パスワードは6文字以上。", "confirm_delete": "アカウント「{name}」を削除しますか？"},
}
for _k, _v in _ACC.items():
    T[_k].update(_v)

# Appareils par compte
_DEV = {
    "en": {"devices_count": "{n}/{max} devices", "show_devices": "Devices", "revoke": "Remove", "last_seen": "seen {t}"},
    "fr": {"devices_count": "{n}/{max} appareils", "show_devices": "Appareils", "revoke": "Retirer", "last_seen": "vu {t}"},
    "mg": {"devices_count": "fitaovana {n}/{max}", "show_devices": "Fitaovana", "revoke": "Esory", "last_seen": "hita {t}"},
    "es": {"devices_count": "{n}/{max} dispositivos", "show_devices": "Dispositivos", "revoke": "Quitar", "last_seen": "visto {t}"},
    "pt": {"devices_count": "{n}/{max} aparelhos", "show_devices": "Aparelhos", "revoke": "Remover", "last_seen": "visto {t}"},
    "de": {"devices_count": "{n}/{max} Geräte", "show_devices": "Geräte", "revoke": "Entfernen", "last_seen": "zuletzt {t}"},
    "it": {"devices_count": "{n}/{max} dispositivi", "show_devices": "Dispositivi", "revoke": "Rimuovi", "last_seen": "visto {t}"},
    "ru": {"devices_count": "устройств: {n}/{max}", "show_devices": "Устройства", "revoke": "Удалить", "last_seen": "был {t}"},
    "zh": {"devices_count": "设备 {n}/{max}", "show_devices": "设备", "revoke": "移除", "last_seen": "上次 {t}"},
    "ja": {"devices_count": "端末 {n}/{max}", "show_devices": "端末", "revoke": "削除", "last_seen": "最終 {t}"},
}
for _k, _v in _DEV.items():
    T[_k].update(_v)

# Pause / reprise, envoi automatique vers l'appareil
_PAUSE = {
    "en": {"pause": "Pause", "resume": "Resume", "paused": "Paused", "auto_save": "Send each file to this device automatically as soon as it is ready", "auto_hint": "Keep this page open. Your browser may ask once to allow several downloads."},
    "fr": {"pause": "Pause", "resume": "Reprendre", "paused": "En pause", "auto_save": "Envoyer chaque fichier sur cet appareil dès qu'il est prêt", "auto_hint": "Gardez cette page ouverte. Le navigateur peut demander une fois d'autoriser plusieurs téléchargements."},
    "mg": {"pause": "Atsaharo", "resume": "Tohizo", "paused": "Natsahatra", "auto_save": "Alefa ho azy any amin'ity fitaovana ity ny fichier tsirairay vao vita", "auto_hint": "Avelao hisokatra ity pejy ity. Mety hanontany indray mandeha ny navigateur raha avela hidina maromaro."},
    "es": {"pause": "Pausa", "resume": "Reanudar", "paused": "En pausa", "auto_save": "Enviar cada archivo a este dispositivo en cuanto esté listo", "auto_hint": "Mantén esta página abierta. El navegador puede pedir permiso una vez para varias descargas."},
    "pt": {"pause": "Pausar", "resume": "Retomar", "paused": "Em pausa", "auto_save": "Enviar cada arquivo para este dispositivo assim que estiver pronto", "auto_hint": "Mantenha esta página aberta. O navegador pode pedir uma vez para permitir vários downloads."},
    "de": {"pause": "Pause", "resume": "Fortsetzen", "paused": "Pausiert", "auto_save": "Jede Datei sofort automatisch an dieses Gerät senden", "auto_hint": "Lass diese Seite offen. Der Browser fragt evtl. einmal nach mehreren Downloads."},
    "it": {"pause": "Pausa", "resume": "Riprendi", "paused": "In pausa", "auto_save": "Invia ogni file a questo dispositivo appena è pronto", "auto_hint": "Tieni aperta questa pagina. Il browser può chiedere una volta di consentire più download."},
    "ru": {"pause": "Пауза", "resume": "Продолжить", "paused": "На паузе", "auto_save": "Сразу отправлять каждый готовый файл на это устройство", "auto_hint": "Не закрывайте страницу. Браузер может один раз спросить разрешение на несколько загрузок."},
    "zh": {"pause": "暂停", "resume": "继续", "paused": "已暂停", "auto_save": "每个文件完成后自动发送到此设备", "auto_hint": "请保持此页面打开。浏览器可能会询问一次是否允许多个下载。"},
    "ja": {"pause": "一時停止", "resume": "再開", "paused": "一時停止中", "auto_save": "完成したファイルを自動でこの端末に送る", "auto_hint": "このページを開いたままにしてください。複数ダウンロードの許可を一度求められることがあります。"},
}
for _k, _v in _PAUSE.items():
    T[_k].update(_v)
