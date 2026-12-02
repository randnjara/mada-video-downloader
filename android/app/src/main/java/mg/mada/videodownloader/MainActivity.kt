package mg.mada.videodownloader

import android.app.Activity
import android.app.AlertDialog
import android.content.ClipboardManager
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.provider.MediaStore
import android.view.WindowManager
import android.webkit.MimeTypeMap
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.CheckBox
import android.widget.EditText
import android.widget.ProgressBar
import android.widget.RadioButton
import android.widget.Spinner
import android.widget.TextView
import androidx.core.content.FileProvider
import com.yausername.ffmpeg.FFmpeg
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import org.json.JSONObject
import java.io.File
import java.io.FileInputStream
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors

class MainActivity : Activity() {

    private val repo = "randnjara/mada-video-downloader"
    private val qualities = linkedMapOf(
        "Best" to 0, "8K (4320p)" to 4320, "4K (2160p)" to 2160, "2K (1440p)" to 1440,
        "1080p" to 1080, "720p" to 720, "480p" to 480, "360p" to 360, "240p" to 240, "144p" to 144,
    )
    private val videoFormats = listOf("mp4", "mkv", "webm")
    private val audioFormats = listOf("mp3", "m4a")

    private val io = Executors.newSingleThreadExecutor()
    private val bg = Executors.newSingleThreadExecutor()
    private val ui = Handler(Looper.getMainLooper())
    @Volatile private var ready = false
    @Volatile private var busy = false

    private lateinit var url: EditText
    private lateinit var modeAudio: RadioButton
    private lateinit var quality: Spinner
    private lateinit var format: Spinner
    private lateinit var items: EditText
    private lateinit var single: CheckBox
    private lateinit var subs: CheckBox
    private lateinit var btn: Button
    private lateinit var progress: ProgressBar
    private lateinit var status: TextView
    private lateinit var log: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        title = "Mada Video  v${BuildConfig.VERSION_NAME}"

        url = findViewById(R.id.url)
        modeAudio = findViewById(R.id.mode_audio)
        quality = findViewById(R.id.quality)
        format = findViewById(R.id.format)
        items = findViewById(R.id.items)
        single = findViewById(R.id.single)
        subs = findViewById(R.id.subs)
        btn = findViewById(R.id.download)
        progress = findViewById(R.id.progress)
        status = findViewById(R.id.status)
        log = findViewById(R.id.log)

        quality.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, qualities.keys.toList())
        setFormats(false)
        findViewById<RadioButton>(R.id.mode_video).setOnCheckedChangeListener { _, checked ->
            setFormats(!checked); quality.isEnabled = checked
        }
        findViewById<Button>(R.id.paste).setOnClickListener {
            val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
            cm.primaryClip?.getItemAt(0)?.coerceToText(this)?.let { url.setText(it.toString().trim()) }
        }
        btn.setOnClickListener { startDownload() }
        btn.isEnabled = false

        handleShare(intent)

        // Fanomanana: yt-dlp + ffmpeg, avy eo fanavaozana ho azy
        io.execute {
            try {
                YoutubeDL.getInstance().init(applicationContext)
                FFmpeg.getInstance().init(applicationContext)
                ready = true
                post { btn.isEnabled = true; status.text = "Vonona" }
                try {
                    val st = YoutubeDL.getInstance().updateYoutubeDL(applicationContext, YoutubeDL.UpdateChannel.STABLE)
                    if (st == YoutubeDL.UpdateStatus.DONE) {
                        appendLog("✓ yt-dlp nohavaozina: ${YoutubeDL.getInstance().versionName(applicationContext)}")
                    }
                } catch (e: Exception) {
                    appendLog("⚠ Tsy afaka nanavao ny yt-dlp: ${e.message}")
                }
            } catch (e: Exception) {
                post { status.text = "✗ Tsy nety ny fanomanana: ${e.message}" }
            }
        }
        bg.execute { checkAppUpdate() }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        handleShare(intent)
    }

    private fun handleShare(i: Intent?) {
        if (i?.action == Intent.ACTION_SEND) {
            val text = i.getStringExtra(Intent.EXTRA_TEXT) ?: return
            Regex("https?://\\S+").find(text)?.let { url.setText(it.value) }
        }
    }

    private fun setFormats(audio: Boolean) {
        format.adapter = ArrayAdapter(
            this, android.R.layout.simple_spinner_dropdown_item, if (audio) audioFormats else videoFormats
        )
    }

    private fun post(r: () -> Unit) = ui.post(r)
    private fun appendLog(s: String) = post { log.append(s + "\n") }

    // ------------------------------------------------------------------ téléchargement
    private fun startDownload() {
        val link = url.text.toString().trim()
        if (link.isEmpty() || !ready || busy) return
        busy = true
        btn.isEnabled = false
        progress.progress = 0
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)

        val audio = modeAudio.isChecked
        val fmt = format.selectedItem as String
        val h = qualities[quality.selectedItem as String] ?: 0
        val pl = items.text.toString().trim()
        val onlyOne = single.isChecked
        val withSubs = subs.isChecked
        appendLog("→ $link")

        io.execute {
            val work = File(cacheDir, "dl").apply { deleteRecursively(); mkdirs() }
            try {
                val req = YoutubeDLRequest(link)
                req.addOption("-o", work.absolutePath + "/%(playlist_title|)s/%(playlist_index&{} - |)s%(title)s.%(ext)s")
                req.addOption("--no-mtime")
                req.addOption("--ignore-errors")
                req.addOption("--windows-filenames")
                req.addOption("--retries", 10)
                req.addOption("--concurrent-fragments", 4)
                req.addOption("--embed-metadata")
                if (onlyOne) req.addOption("--no-playlist")
                if (pl.isNotEmpty()) req.addOption("--playlist-items", pl)
                if (audio) {
                    req.addOption("-f", "bestaudio/best")
                    req.addOption("-x")
                    req.addOption("--audio-format", fmt)
                    if (fmt == "mp3") req.addOption("--audio-quality", "320K")
                } else {
                    val lim = if (h > 0) "[height<=$h]" else ""
                    val sel = if (fmt == "mp4")
                        "bestvideo$lim[ext=mp4]+bestaudio[ext=m4a]/bestvideo$lim+bestaudio/best$lim/best"
                    else "bestvideo$lim+bestaudio/best$lim/best"
                    req.addOption("-f", sel)
                    req.addOption("--merge-output-format", fmt)
                }
                if (withSubs) {
                    req.addOption("--write-subs")
                    req.addOption("--write-auto-subs")
                    req.addOption("--sub-langs", "fr,en,mg")
                    if (!audio && fmt != "webm") req.addOption("--embed-subs")
                }

                YoutubeDL.getInstance().execute(req, "dl", false) { p, eta, line ->
                    post {
                        progress.progress = p.toInt().coerceIn(0, 100)
                        status.text = if (line.startsWith("[download]")) line.removePrefix("[download]").trim() else "${p.toInt()}%  ETA ${eta}s"
                    }
                }
                val saved = publish(work)
                appendLog("✓ Fichier $saved voatahiry ao amin'ny Download/MadaVideo")
                post { status.text = "Vita ✓"; progress.progress = 100 }
            } catch (e: Exception) {
                // --ignore-errors: mety efa nisy fichier tafidina na dia nisy olana aza
                val saved = try { publish(work) } catch (_: Exception) { 0 }
                appendLog("⚠ ${e.message?.lines()?.lastOrNull { it.isNotBlank() } ?: e}")
                post { status.text = if (saved > 0) "Vita, fichier $saved (nisy tsy tafidina)" else "✗ Tsy nety" }
            } finally {
                work.deleteRecursively()
                busy = false
                post {
                    btn.isEnabled = true
                    window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                }
            }
        }
    }

    /** Mamindra ireo fichier vita ho any amin'ny Download/MadaVideo (hita ao amin'ny galerie / gestionnaire). */
    private fun publish(work: File): Int {
        var n = 0
        work.walkTopDown().filter { it.isFile && !it.name.endsWith(".part") && !it.name.endsWith(".ytdl") }.forEach { f ->
            val rel = f.parentFile!!.relativeTo(work).path
            val sub = if (rel.isEmpty()) "MadaVideo" else "MadaVideo/$rel"
            val mime = MimeTypeMap.getSingleton().getMimeTypeFromExtension(f.extension.lowercase()) ?: "application/octet-stream"
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val values = ContentValues().apply {
                    put(MediaStore.Downloads.DISPLAY_NAME, f.name)
                    put(MediaStore.Downloads.MIME_TYPE, mime)
                    put(MediaStore.Downloads.RELATIVE_PATH, "${Environment.DIRECTORY_DOWNLOADS}/$sub")
                    put(MediaStore.Downloads.IS_PENDING, 1)
                }
                val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values) ?: return@forEach
                contentResolver.openOutputStream(uri)!!.use { out -> FileInputStream(f).use { it.copyTo(out) } }
                values.clear(); values.put(MediaStore.Downloads.IS_PENDING, 0)
                contentResolver.update(uri, values, null, null)
            } else {
                @Suppress("DEPRECATION")
                val dir = File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), sub).apply { mkdirs() }
                f.copyTo(File(dir, f.name), overwrite = true)
            }
            f.delete()
            n++
        }
        return n
    }

    // ------------------------------------------------------------------ fanavaozana ny app
    private fun checkAppUpdate() {
        try {
            val c = URL("https://api.github.com/repos/$repo/releases/latest").openConnection() as HttpURLConnection
            c.setRequestProperty("Accept", "application/vnd.github+json")
            c.connectTimeout = 10000; c.readTimeout = 10000
            val json = JSONObject(c.inputStream.bufferedReader().readText())
            val tag = json.getString("tag_name").removePrefix("v")
            if (!isNewer(tag, BuildConfig.VERSION_NAME)) return
            val assets = json.getJSONArray("assets")
            var apkUrl: String? = null
            for (i in 0 until assets.length()) {
                val a = assets.getJSONObject(i)
                if (a.getString("name").endsWith(".apk")) apkUrl = a.getString("browser_download_url")
            }
            val dl = apkUrl ?: return
            post {
                if (isFinishing) return@post
                AlertDialog.Builder(this)
                    .setTitle("Version vaovao $tag")
                    .setMessage("Misy version vaovao an'ny Mada Video. Havaozina izao ve?")
                    .setPositiveButton("Eny") { _, _ -> bg.execute { downloadAndInstall(dl) } }
                    .setNegativeButton("Tsy izao", null)
                    .show()
            }
        } catch (_: Exception) { /* tsy misy internet: tsy maninona */ }
    }

    private fun isNewer(remote: String, local: String): Boolean {
        fun parts(v: String) = v.split("-")[0].split(".").map { it.toIntOrNull() ?: 0 }
        val r = parts(remote); val l = parts(local)
        for (i in 0 until maxOf(r.size, l.size)) {
            val a = r.getOrElse(i) { 0 }; val b = l.getOrElse(i) { 0 }
            if (a != b) return a > b
        }
        return false
    }

    private fun downloadAndInstall(link: String) {
        try {
            post { status.text = "Maka ny version vaovao…" }
            val out = File(cacheDir, "update.apk")
            var conn = URL(link).openConnection() as HttpURLConnection
            conn.instanceFollowRedirects = true
            // GitHub manao redirect mankany amin'ny domaine hafa
            var redirects = 0
            while (conn.responseCode in 300..399 && redirects++ < 5) {
                val loc = conn.getHeaderField("Location")
                conn = URL(loc).openConnection() as HttpURLConnection
            }
            val total = conn.contentLengthLong
            conn.inputStream.use { input ->
                out.outputStream().use { o ->
                    val buf = ByteArray(64 * 1024); var done = 0L; var r: Int
                    while (input.read(buf).also { r = it } > 0) {
                        o.write(buf, 0, r); done += r
                        if (total > 0) { val p = (done * 100 / total).toInt(); post { progress.progress = p } }
                    }
                }
            }
            val uri: Uri = FileProvider.getUriForFile(this, "$packageName.files", out)
            val i = Intent(Intent.ACTION_VIEW).apply {
                setDataAndType(uri, "application/vnd.android.package-archive")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            post { startActivity(i) }
        } catch (e: Exception) {
            appendLog("✗ Fanavaozana: ${e.message}")
        }
    }
}
