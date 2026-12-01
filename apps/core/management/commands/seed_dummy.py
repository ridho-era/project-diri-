from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import (
    BKContact,
    PageContent,
)

from apps.emotions.models import Emotion, EmotionStrategy

from apps.situations.models import SituationCard

from apps.reflection.models import (
    PauseStep,
    ReflectionQuestion,
    Strategy,
)


EMOTIONS = [
    {
        "name": "Senang",
        "slug": "senang",
        "description": (
            "Perasaan menyenangkan yang dapat muncul ketika "
            "mengalami sesuatu yang disukai, merasa dekat "
            "dengan seseorang, atau mencapai sesuatu. "
            "Setiap orang dapat mengalami rasa senang "
            "dengan cara yang berbeda."
        ),
        "common_signs": (
            "Sebagian orang mungkin tersenyum, merasa lebih "
            "bersemangat, ingin berbagi cerita, atau merasa "
            "lebih ringan. Tidak semua tanda harus muncul."
        ),
        "sample_expression": (
            "Aku senang karena berhasil menyelesaikan tugasku."
        ),
        "nuance_note": (
            "Rasa senang tidak harus selalu terlihat dari "
            "senyuman. Setiap orang dapat mengekspresikannya "
            "dengan cara yang berbeda."
        ),
        "color_hex": "#F2C66D",
        "icon": "sun",
        "order": 1,
    },
    {
        "name": "Sedih",
        "slug": "sedih",
        "description": (
            "Perasaan yang dapat muncul ketika kehilangan "
            "sesuatu, mengalami kekecewaan, atau menghadapi "
            "keadaan yang tidak sesuai harapan."
        ),
        "common_signs": (
            "Sebagian orang mungkin ingin menyendiri, lebih "
            "mudah menangis, merasa kurang bersemangat, "
            "atau ingin mendapatkan dukungan."
        ),
        "sample_expression": (
            "Aku sedih karena belum bisa mencapai hal "
            "yang kuharapkan."
        ),
        "nuance_note": (
            "Tidak semua orang menunjukkan kesedihan dengan "
            "menangis. Ada yang memilih diam atau ingin "
            "bercerita kepada orang lain."
        ),
        "color_hex": "#8BB8D8",
        "icon": "cloud",
        "order": 2,
    },
    {
        "name": "Marah",
        "slug": "marah",
        "description": (
            "Perasaan yang dapat muncul ketika mengalami "
            "perlakuan yang dianggap tidak adil, merasa "
            "terganggu, atau menghadapi sesuatu yang "
            "tidak sesuai harapan."
        ),
        "common_signs": (
            "Sebagian orang mungkin merasa tubuh menegang, "
            "berbicara lebih cepat, wajah terasa panas, "
            "atau ingin segera menyampaikan keberatan."
        ),
        "sample_expression": (
            "Aku marah karena merasa pendapatku "
            "tidak didengarkan."
        ),
        "nuance_note": (
            "Merasa marah adalah pengalaman manusiawi. "
            "Kita tetap dapat memilih cara menyampaikan "
            "perasaan dengan aman dan menghargai orang lain."
        ),
        "color_hex": "#D88A78",
        "icon": "flame",
        "order": 3,
    },
    {
        "name": "Takut",
        "slug": "takut",
        "description": (
            "Perasaan yang dapat muncul ketika menghadapi "
            "sesuatu yang dianggap mengancam, belum dikenal, "
            "atau terasa tidak pasti."
        ),
        "common_signs": (
            "Sebagian orang mungkin merasa jantung berdebar, "
            "ingin menjauh, berkeringat, atau membutuhkan "
            "waktu untuk merasa lebih aman."
        ),
        "sample_expression": (
            "Aku takut karena belum tahu apa yang akan terjadi."
        ),
        "nuance_note": (
            "Hal yang membuat seseorang takut bisa berbeda "
            "dari orang lain. Kamu tidak harus membandingkan "
            "perasaanmu dengan pengalaman orang lain."
        ),
        "color_hex": "#A99BD4",
        "icon": "shield",
        "order": 4,
    },
    {
        "name": "Kecewa",
        "slug": "kecewa",
        "description": (
            "Perasaan yang dapat muncul ketika kenyataan "
            "berbeda dari harapan atau usaha belum "
            "memberikan hasil yang diinginkan."
        ),
        "common_signs": (
            "Sebagian orang mungkin merasa kurang bersemangat, "
            "ingin beristirahat, diam sejenak, atau "
            "memikirkan kembali harapannya."
        ),
        "sample_expression": (
            "Aku kecewa karena hasilnya belum sesuai "
            "dengan usahaku."
        ),
        "nuance_note": (
            "Kecewa tidak berarti usahamu tidak berharga. "
            "Kamu boleh mengambil waktu untuk memahami "
            "apa yang kamu rasakan."
        ),
        "color_hex": "#D8A17B",
        "icon": "cloud-rain",
        "order": 5,
    },
    {
        "name": "Malu",
        "slug": "malu",
        "description": (
            "Perasaan yang dapat muncul ketika merasa "
            "diperhatikan, melakukan sesuatu yang dianggap "
            "tidak sesuai harapan, atau berada dalam "
            "situasi sosial yang baru."
        ),
        "common_signs": (
            "Sebagian orang mungkin ingin menunduk, "
            "menghindari perhatian, tersipu, atau "
            "membutuhkan waktu untuk merasa nyaman."
        ),
        "sample_expression": (
            "Aku malu karena melakukan kesalahan "
            "di depan teman-teman."
        ),
        "nuance_note": (
            "Setiap orang pernah mengalami situasi yang "
            "membuatnya malu. Kamu tidak perlu merendahkan "
            "diri karena pengalaman tersebut."
        ),
        "color_hex": "#D89CB5",
        "icon": "flower",
        "order": 6,
    },
    {
        "name": "Cemas ringan",
        "slug": "cemas-ringan",
        "description": (
            "Perasaan khawatir atau tidak tenang yang "
            "kadang muncul ketika memikirkan sesuatu "
            "yang belum pasti atau akan dihadapi."
        ),
        "common_signs": (
            "Sebagian orang mungkin memikirkan banyak "
            "kemungkinan, merasa gelisah, sulit duduk "
            "tenang, atau ingin memastikan sesuatu."
        ),
        "sample_expression": (
            "Aku merasa sedikit khawatir karena "
            "besok ada kegiatan baru."
        ),
        "nuance_note": (
            "Perasaan khawatir dapat dialami setiap orang. "
            "Konten ini hanya membantu mengenali perasaan, "
            "bukan menilai atau menentukan kondisi seseorang."
        ),
        "color_hex": "#D9B86C",
        "icon": "wind",
        "order": 7,
    },
    {
        "name": "Bangga",
        "slug": "bangga",
        "description": (
            "Perasaan positif yang dapat muncul ketika "
            "menghargai usaha, perkembangan, atau sesuatu "
            "yang berhasil dilakukan."
        ),
        "common_signs": (
            "Sebagian orang mungkin merasa lebih percaya "
            "diri, tersenyum, bersyukur, atau ingin "
            "mengapresiasi proses yang telah dijalani."
        ),
        "sample_expression": (
            "Aku bangga karena sudah berani mencoba "
            "meskipun awalnya merasa gugup."
        ),
        "nuance_note": (
            "Kamu boleh menghargai pencapaian kecil "
            "maupun besar. Setiap proses memiliki "
            "maknanya sendiri."
        ),
        "color_hex": "#83B69B",
        "icon": "award",
        "order": 8,
    },
]


SITUATIONS = [
    {
        "title": "Mendapat kritik dari guru atau teman",
        "slug": "mendapat-kritik",
        "description": (
            "Kamu menerima masukan atau kritik dari guru "
            "maupun teman tentang tugas atau hal yang "
            "sudah kamu kerjakan."
        ),
        "category": SituationCard.CATEGORY_SCHOOL,
        "emotions": [
            "sedih",
            "marah",
            "kecewa",
            "malu",
        ],
        "order": 1,
    },
    {
        "title": "Mengalami salah paham",
        "slug": "mengalami-salah-paham",
        "description": (
            "Kamu dan temanmu memiliki pemahaman yang "
            "berbeda sehingga percakapan menjadi kurang "
            "nyaman."
        ),
        "category": SituationCard.CATEGORY_FRIENDSHIP,
        "emotions": [
            "marah",
            "sedih",
            "kecewa",
            "cemas-ringan",
        ],
        "order": 2,
    },
    {
        "title": "Gugup saat presentasi",
        "slug": "gugup-saat-presentasi",
        "description": (
            "Kamu mendapat giliran menyampaikan tugas "
            "di depan kelas dan ingin menyampaikan "
            "materi dengan baik."
        ),
        "category": SituationCard.CATEGORY_SCHOOL,
        "emotions": [
            "cemas-ringan",
            "takut",
            "malu",
            "bangga",
        ],
        "order": 3,
    },
    {
        "title": "Mendapat nilai yang belum sesuai harapan",
        "slug": "nilai-belum-sesuai-harapan",
        "description": (
            "Kamu menerima hasil tugas atau ujian yang "
            "belum sesuai dengan harapanmu."
        ),
        "category": SituationCard.CATEGORY_SCHOOL,
        "emotions": [
            "kecewa",
            "sedih",
            "marah",
            "cemas-ringan",
        ],
        "order": 4,
    },
    {
        "title": "Berbeda pendapat dengan teman",
        "slug": "berbeda-pendapat-dengan-teman",
        "description": (
            "Kamu dan temanmu mempunyai pandangan berbeda "
            "ketika berdiskusi atau menentukan sesuatu."
        ),
        "category": SituationCard.CATEGORY_FRIENDSHIP,
        "emotions": [
            "marah",
            "kecewa",
            "cemas-ringan",
            "sedih",
        ],
        "order": 5,
    },
    {
        "title": "Berada di lingkungan baru",
        "slug": "berada-di-lingkungan-baru",
        "description": (
            "Kamu berada di tempat atau lingkungan baru "
            "dan belum mengenal banyak orang."
        ),
        "category": SituationCard.CATEGORY_SELF,
        "emotions": [
            "cemas-ringan",
            "takut",
            "malu",
            "senang",
        ],
        "order": 6,
    },
]


STRATEGIES = [
    {
        "name": "Mengambil jeda yang aman",
        "slug": "mengambil-jeda-aman",
        "kind": Strategy.TYPE_PAUSE,
        "summary": (
            "Berikan waktu kepada diri sendiri sebelum "
            "menentukan respons. Pilih tempat yang "
            "nyaman dan aman."
        ),
        "steps": [
            "Berhenti sejenak.",
            "Cari posisi atau tempat yang terasa nyaman.",
            "Berikan waktu untuk memahami situasi.",
            "Pikirkan respons yang ingin kamu pilih."
        ],
        "order": 1,
    },
    {
        "name": "Bernapas perlahan",
        "slug": "bernapas-perlahan",
        "kind": Strategy.TYPE_BREATHING,
        "summary": (
            "Arahkan perhatian pada napas dan lakukan "
            "dengan perlahan tanpa memaksakan diri."
        ),
        "steps": [
            "Ambil posisi yang nyaman.",
            "Tarik napas secara perlahan.",
            "Hembuskan napas dengan nyaman.",
            "Ulangi sesuai kenyamananmu."
        ],
        "order": 2,
    },
    {
        "name": "Menulis perasaan",
        "slug": "menulis-perasaan",
        "kind": Strategy.TYPE_WRITING,
        "summary": (
            "Menulis dapat menjadi salah satu cara "
            "untuk menyusun pikiran dan memahami "
            "apa yang sedang dirasakan."
        ),
        "steps": [
            "Pilih media untuk menulis.",
            "Tuliskan situasi yang ingin dipahami.",
            "Gunakan kata-katamu sendiri.",
            "Simpan tulisan di tempat pribadi jika diperlukan."
        ],
        "order": 3,
    },
    {
        "name": "Berbicara dengan orang tepercaya",
        "slug": "bicara-orang-tepercaya",
        "kind": Strategy.TYPE_TALKING,
        "summary": (
            "Kamu dapat berbagi cerita dengan orang "
            "yang kamu percaya dan merasa nyaman "
            "untuk diajak berbicara."
        ),
        "steps": [
            "Pilih orang yang kamu percaya.",
            "Tentukan waktu dan tempat yang nyaman.",
            "Ceritakan hal yang ingin kamu sampaikan.",
            "Kamu boleh meminta waktu jika belum siap."
        ],
        "order": 4,
    },
    {
        "name": "Meminta bantuan",
        "slug": "meminta-bantuan",
        "kind": Strategy.TYPE_HELP,
        "summary": (
            "Meminta bantuan kepada guru BK atau "
            "orang dewasa tepercaya merupakan salah "
            "satu pilihan yang boleh kamu lakukan."
        ),
        "steps": [
            "Kenali hal yang ingin kamu minta bantuannya.",
            "Pilih guru BK atau orang dewasa tepercaya.",
            "Sampaikan kebutuhanmu dengan cara yang nyaman.",
            "Tanyakan langkah selanjutnya jika diperlukan."
        ],
        "order": 5,
    },
]


PAUSE_STEPS = [
    {
        "title": "Berhenti sejenak",
        "instruction": (
            "Berikan dirimu waktu sejenak sebelum "
            "bereaksi. Kamu tidak harus langsung "
            "menentukan jawaban atau tindakan."
        ),
        "duration_seconds": None,
        "order": 1,
    },
    {
        "title": "Perhatikan napas",
        "instruction": (
            "Arahkan perhatian pada napas. Tarik dan "
            "hembuskan napas secara perlahan sesuai "
            "kenyamananmu. Tidak perlu memaksakan diri."
        ),
        "duration_seconds": 30,
        "order": 2,
    },
    {
        "title": "Beri nama pada perasaan",
        "instruction": (
            "Coba gunakan kata-katamu sendiri untuk "
            "menggambarkan apa yang sedang kamu rasakan. "
            "Kamu boleh belum menemukan kata yang tepat."
        ),
        "duration_seconds": None,
        "order": 3,
    },
    {
        "title": "Pertimbangkan pilihan yang aman",
        "instruction": (
            "Pikirkan respons yang bisa dilakukan dengan "
            "aman dan tetap menghargai dirimu maupun "
            "orang lain. Kamu boleh meminta bantuan."
        ),
        "duration_seconds": None,
        "order": 4,
    },
]


REFLECTION_QUESTIONS = [
    {
        "stage": ReflectionQuestion.STAGE_SITUATION,
        "text": "Apa yang sedang terjadi?",
        "hint": (
            "Ceritakan situasi yang ingin kamu pahami "
            "dengan kata-katamu sendiri."
        ),
        "options": [],
        "is_optional": True,
        "order": 1,
    },
    {
        "stage": ReflectionQuestion.STAGE_EMOTION,
        "text": "Apa yang kamu rasakan?",
        "hint": (
            "Kamu dapat menggunakan satu kata atau "
            "beberapa kata. Tidak ada jawaban yang "
            "harus sama dengan orang lain."
        ),
        "options": [
            "Senang",
            "Sedih",
            "Marah",
            "Takut",
            "Kecewa",
            "Malu",
            "Cemas ringan",
            "Bangga",
            "Emosi lain",
        ],
        "is_optional": True,
        "order": 2,
    },
    {
        "stage": ReflectionQuestion.STAGE_NEED,
        "text": "Apa yang mungkin kamu butuhkan sekarang?",
        "hint": (
            "Misalnya waktu untuk beristirahat, "
            "didengarkan, ditemani, atau mendapatkan "
            "informasi."
        ),
        "options": [],
        "is_optional": True,
        "order": 3,
    },
    {
        "stage": ReflectionQuestion.STAGE_RESPONSE,
        "text": "Respons apa yang bisa kamu pilih dengan aman?",
        "hint": (
            "Pikirkan satu langkah kecil yang nyaman "
            "dan dapat kamu lakukan. Meminta bantuan "
            "juga merupakan pilihan."
        ),
        "options": [],
        "is_optional": True,
        "order": 4,
    },
]


PAGES = [
    {
        "page_slug": "privasi",
        "title": "Privasi",
        "summary": (
            "Penjelasan mengenai data dan privasi "
            "pengguna DIRI+."
        ),
        "body": """
DIRI+ dirancang sebagai media psikoedukasi pengenalan emosi dan refleksi diri bagi siswa kelas X SMA.

Halaman publik dan Mode Latihan dapat digunakan tanpa akun. Pada Mode Latihan, jawaban hanya berada di memori halaman browser; tidak dikirim ke server, tidak disimpan ke database, dan tidak menggunakan localStorage. Jawaban yang belum diunduh akan hilang saat halaman ditutup atau dimuat ulang.

Akun siswa dibuat dan diberikan oleh Admin sekolah. Siswa tidak dapat mendaftar secara mandiri. Sistem hanya menggunakan alias dan kelas, tanpa meminta nama lengkap, NISN, alamat, atau surel.

Pada Mode Jurnal, jawaban hanya disimpan ke server bila siswa menekan tombol Simpan ke jurnal saya. Entri bersifat pribadi secara bawaan. Guru BK kelas siswa hanya dapat membaca entri yang dibagikan siswa; siswa dapat mencabut akses tersebut. Catatan jurnal dienkripsi di database.

Admin tidak memiliki tampilan untuk membaca isi jurnal atau catatan tindak lanjut Guru BK. Jurnal bukan sistem pemantauan.

Data kontak dan rujukan bantuan harus diisi serta diverifikasi oleh sekolah sebelum dipublikasikan. Data contoh pada tahap pengembangan merupakan data dummy.

Gunakan perangkat yang nyaman dan pertimbangkan privasimu ketika memakai fitur cetak atau unduh.
""".strip(),
        "order": 1,
    },
    {
        "page_slug": "batas-layanan",
        "title": "Batas Layanan DIRI+",
        "summary": (
            "Hal yang dapat dan tidak dapat dilakukan "
            "oleh DIRI+."
        ),
        "body": """
DIRI+ merupakan media psikoedukasi untuk membantu siswa mengenali emosi, memahami situasi sehari-hari, dan mempertimbangkan respons yang aman.

DIRI+ bukan alat diagnosis, bukan alat untuk memberikan nilai atau skor kondisi emosi, dan bukan pengganti layanan bimbingan dan konseling bersama guru BK.

Setiap orang dapat merasakan emosi yang berbeda ketika menghadapi situasi yang serupa. Materi dan contoh di website ini tidak menentukan perasaan seseorang.

Kamu boleh melewati pertanyaan atau aktivitas yang belum nyaman untuk dilakukan.

DIRI+ bukan layanan konseling darurat dan tidak menyediakan pemantauan keadaan pengguna secara langsung.

Apabila kamu membutuhkan dukungan, kamu dapat berbicara dengan guru BK, orang tua, wali, atau orang dewasa tepercaya.

Apabila kamu merasa berada dalam bahaya atau membutuhkan pertolongan segera, hubungi orang dewasa tepercaya atau layanan pertolongan resmi yang tersedia di lingkunganmu.
""".strip(),
        "order": 2,
    },
    {
        "page_slug": "tentang",
        "title": "Tentang DIRI+",
        "summary": (
            "Mengenal tujuan dan penggunaan website DIRI+."
        ),
        "body": """
DIRI+ adalah media interaktif pengenalan emosi dan refleksi diri untuk siswa kelas X SMA.

Nama DIRI+ menggambarkan proses mengenali diri, mengidentifikasi emosi, mempertimbangkan respons adaptif, dan melakukan introspeksi atau refleksi.

Website ini menyediakan materi pengenalan emosi, kartu situasi sehari-hari, panduan jeda sebelum merespons, pertanyaan refleksi, dan contoh strategi yang dapat dipertimbangkan.

DIRI+ dirancang sebagai pelengkap kegiatan layanan bimbingan pribadi. Pengguna tidak diwajibkan menyelesaikan seluruh aktivitas.

Gunakan materi secara bertahap dan pilih aktivitas yang terasa nyaman.

DIRI+ bukan alat diagnosis dan tidak menggantikan dukungan dari guru BK atau orang dewasa tepercaya.
""".strip(),
        "order": 3,
    },
    {
        "page_slug": "aksesibilitas",
        "title": "Aksesibilitas",
        "summary": "Cara menggunakan DIRI+ dengan berbagai kebutuhan akses.",
        "body": "DIRI+ dirancang agar dapat digunakan melalui keyboard dan layar ponsel. Gunakan tombol Tab untuk berpindah antarelemen, Enter atau Spasi untuk mengaktifkan tombol, dan tombol Lewati bila sebuah latihan tidak nyaman. Animasi jeda menghormati pengaturan prefers-reduced-motion pada perangkat. Bila menemukan teks yang sulit dibaca atau bagian yang tidak dapat diakses, sampaikan masukan melalui Guru BK atau formulir umpan balik saat diaktifkan.",
        "order": 4,
    },
]


class Command(BaseCommand):
    help = (
        "Mengisi konten dummy DIRI+ secara idempoten."
    )

    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write(
            self.style.NOTICE(
                "Memulai pengisian data dummy DIRI+..."
            )
        )

        emotion_map = {}

        # =============================================
        # 1. EMOSI
        # =============================================

        for data in EMOTIONS:
            slug = data["slug"]

            obj, created = Emotion.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": data["name"],
                    "description": data["description"],
                    "common_signs": data["common_signs"],
                    "sample_expression": data["sample_expression"],
                    "example": data["sample_expression"],
                    "nuance_note": data["nuance_note"],
                    "color_hex": data["color_hex"],
                    "color": data["color_hex"],
                    "icon": data["icon"],
                    "order": data["order"],
                    "is_published": True,
                },
            )

            emotion_map[slug] = obj

        self.stdout.write(
            self.style.SUCCESS(
                f"Emosi: {len(emotion_map)} data diproses."
            )
        )

        # =============================================
        # 2. SITUASI DAN RELASI EMOSI
        # =============================================

        for data in SITUATIONS:

            obj, created = SituationCard.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "description": data["description"],
                    "category": data["category"],
                    "educational_note": (
                        "Banyak orang dapat merasakan hal yang berbeda dalam situasi ini. "
                        "Tidak ada jawaban tunggal yang benar; perhatikan pengalamanmu sendiri."
                    ),
                    "order": data["order"],
                    "is_published": True,
                },
            )

            selected_emotions = [
                emotion_map[slug]
                for slug in data["emotions"]
            ]

            # Menyamakan relasi situasi dengan data seed.
            # Ini bukan pilihan emosi dari siswa.
            obj.emotions.set(selected_emotions)

        self.stdout.write(
            self.style.SUCCESS(
                f"Situasi: {len(SITUATIONS)} data diproses."
            )
        )

        # =============================================
        # 3. STRATEGI
        # =============================================

        for data in STRATEGIES:

            Strategy.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "name": data["name"],
                    "kind": data["kind"],
                    "summary": data["summary"],
                    "title": data["name"],
                    "description": data["summary"],
                    "category": data["kind"],
                    "safety_note": "Pilih langkah yang terasa aman dan nyaman. Strategi ini tidak menggantikan bantuan profesional.",
                    "steps": data["steps"],
                    "order": data["order"],
                    "is_published": True,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Strategi: {len(STRATEGIES)} data diproses."
            )
        )

        # Relasi materi emosi-strategi; bukan pemilihan strategi otomatis.
        emotion_strategy_map = {
            "senang": ["menulis-perasaan", "bicara-orang-tepercaya"],
            "sedih": ["menulis-perasaan", "bicara-orang-tepercaya", "meminta-bantuan"],
            "marah": ["mengambil-jeda-aman", "bernapas-perlahan", "bicara-orang-tepercaya"],
            "takut": ["mengambil-jeda-aman", "bernapas-perlahan", "meminta-bantuan"],
            "kecewa": ["menulis-perasaan", "mengambil-jeda-aman", "bicara-orang-tepercaya"],
            "malu": ["bernapas-perlahan", "menulis-perasaan", "bicara-orang-tepercaya"],
            "cemas-ringan": ["bernapas-perlahan", "mengambil-jeda-aman", "meminta-bantuan"],
            "bangga": ["menulis-perasaan", "bicara-orang-tepercaya"],
        }
        for emotion_slug, strategy_slugs in emotion_strategy_map.items():
            emotion = Emotion.objects.get(slug=emotion_slug)
            for strategy_slug in strategy_slugs:
                strategy = Strategy.objects.get(slug=strategy_slug)
                EmotionStrategy.objects.get_or_create(emotion=emotion, strategy=strategy)

        # =============================================
        # 4. LANGKAH JEDA
        # =============================================

        for data in PAUSE_STEPS:

            PauseStep.objects.update_or_create(
                title=data["title"],
                defaults={
                    "instruction": data["instruction"],
                    "duration_seconds": data["duration_seconds"],
                    "order": data["order"],
                    "is_published": True,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Langkah jeda: {len(PAUSE_STEPS)} data diproses."
            )
        )

        # =============================================
        # 5. PERTANYAAN REFLEKSI
        # =============================================

        for data in REFLECTION_QUESTIONS:

            ReflectionQuestion.objects.update_or_create(
                stage=data["stage"],
                defaults={
                    "text": data["text"],
                    "prompt": data["text"],
                    "hint": data["hint"],
                    "helper_text": data["hint"],
                    "options": data["options"],
                    "is_optional": data["is_optional"],
                    "is_skippable": data["is_optional"],
                    "step_no": {"situation": 1, "emotion": 2, "need": 3, "response": 4}[data["stage"]],
                    "order": data["order"],
                    "is_published": True,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Pertanyaan refleksi: "
                f"{len(REFLECTION_QUESTIONS)} data diproses."
            )
        )

        # =============================================
        # 6. HALAMAN INFORMASI
        # =============================================

        for data in PAGES:

            PageContent.objects.update_or_create(
                page_slug=data["page_slug"],
                defaults={
                    "title": data["title"],
                    "summary": data["summary"],
                    "body": data["body"],
                    "order": data["order"],
                    "is_published": True,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Halaman informasi: {len(PAGES)} data diproses."
            )
        )

        # =============================================
        # 7. KONTAK BK PLACEHOLDER
        # =============================================

        BKContact.objects.update_or_create(
            service_name="Kontak Guru BK (contoh)",
            defaults={
                "description": (
                    "Kontak ini merupakan data contoh. "
                    "Sekolah perlu mengisi dan memverifikasi "
                    "informasi resmi sebelum digunakan."
                ),
                "phone": "",
                "whatsapp": "",
                "email": "",
                "location": "Diisi sekolah",
                "service_hours": "Diisi sekolah",
                "is_placeholder": True,
                "is_published": True,
                "order": 1,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Kontak BK placeholder berhasil diproses."
            )
        )

        # =============================================
        # SELESAI
        # =============================================

        self.stdout.write("")

        self.stdout.write(
            self.style.SUCCESS(
                "Seed dummy DIRI+ selesai."
            )
        )

        self.stdout.write(
            "Tidak ada data identitas siswa atau jawaban refleksi "
            "yang dibuat."
        )