
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from complaints.models import Complaint

try:
    from PIL import Image
except ImportError:
    Image = None


def _png(color: tuple[int, int, int], name: str) -> ContentFile:
    if Image is None:
        return ContentFile(b"", name=name)
    img = Image.new("RGB", (64, 64), color)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return ContentFile(buf.getvalue(), name=name)


def _sample_rows():
   
    return [
        (
            "Water leakage in Block A basement",
            "Main pipe joint leaking since Monday. Water pooling near electrical meter.",
            "Water",
            Complaint.Status.RESOLVED,
            False,
            0.12,
            0.91,
            (59, 130, 246),
        ),
        (
            "Garbage not collected for two days",
            "Bins overflowing on Lane 4. Sanitation truck not visiting.",
            "Garbage",
            Complaint.Status.IN_PROGRESS,
            False,
            0.18,
            0.88,
            (34, 197, 94),
        ),
        (
            "Street light outage near Gate 3",
            "Pole light completely dead. No illumination on walking path.",
            "Electricity",
            Complaint.Status.RESOLVED,
            False,
            0.09,
            0.93,
            (234, 179, 8),
        ),
        (
            "Pothole on main road near school",
            "Large pothole causing accidents. Needs urgent repair.",
            "Road",
            Complaint.Status.OPEN,
            False,
            0.22,
            0.86,
            (120, 113, 108),
        ),
        (
            "Drain blocked near market",
            "Sewage overflow on street. Strong smell.",
            "Sewage",
            Complaint.Status.IN_PROGRESS,
            False,
            0.25,
            0.87,
            (100, 116, 139),
        ),
        (
            "Water leakage in Block A basement",
            "Same leak as reported — duplicate check demo.",
            "Water",
            Complaint.Status.OPEN,
            True,
            0.82,
            0.79,
            (59, 130, 246),
        ),
        (
            "Noise from construction site 6am",
            "Construction noise before permitted hours.",
            "Other",
            Complaint.Status.RESOLVED,
            False,
            0.15,
            0.75,
            (168, 85, 247),
        ),
        (
            "Broken bench in community park",
            "Wooden bench broken, sharp edges unsafe for children.",
            "Other",
            Complaint.Status.OPEN,
            False,
            0.11,
            0.72,
            (139, 92, 246),
        ),
        (
            "Transformer sparking near Block C",
            "Visible sparks from transformer box. Risk of fire.",
            "Electricity",
            Complaint.Status.IN_PROGRESS,
            False,
            0.31,
            0.90,
            (251, 191, 36),
        ),
        (
            "Garbage dump near playground",
            "Illegal dumping of construction debris.",
            "Garbage",
            Complaint.Status.RESOLVED,
            True,
            0.76,
            0.85,
            (52, 211, 153),
        ),
    ]


class Command(BaseCommand):
    help = "Create synthetic complaints for dashboard / demo."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete all complaints before seeding.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            n = Complaint.objects.count()
            Complaint.objects.all().delete()
            self.stdout.write(self.style.WARNING(f"Deleted {n} existing complaints."))

        if Image is None:
            self.stdout.write(self.style.WARNING("Pillow not installed; seeding without images."))

        tech = {
            "Water": ("Plumber", "Rajesh Kumar"),
            "Garbage": ("Sanitation Worker", "Priya Nair"),
            "Electricity": ("Electrician", "Suresh Mehta"),
            "Road": ("Civil Engineer", "Amit Sharma"),
            "Sewage": ("Plumber / Drain Technician", "Ramesh Joshi"),
            "Other": ("General Maintenance", "Kiran Patel"),
        }

        first_by_category: dict[str, Complaint] = {}
        created = 0
        for i, row in enumerate(_sample_rows()):
            title, desc, cat, status, is_dup, dup_p, ai_c, rgb = row
            tname, ttype = tech.get(cat, tech["Other"])
            wo = f"{title}\n\nAssigned: {tname} ({ttype}).\n\n[Demo work order seed #{i+1}]"

            c = Complaint(
                title=title,
                description=desc,
                category=cat,
                technician_type=ttype,
                technician_name=tname,
                work_order=wo,
                status=status,
                is_duplicate=is_dup,
                duplicate_of=None,
                image_label=cat if cat != "Other" else "Others",
                ai_confidence=ai_c,
                duplicate_probability=dup_p,
            )
            if is_dup and cat in first_by_category:
                c.duplicate_of = first_by_category[cat]

            if Image is not None:
                c.image.save(
                    f"seed_{i}_{cat.lower()}.png",
                    _png(rgb, f"seed_{i}.png"),
                    save=False,
                )

            c.save()
            if cat not in first_by_category:
                first_by_category[cat] = c
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Created {created} synthetic complaints."))
        self.stdout.write(
            "Tip: open the dashboard — totals, resolved, in-progress, and duplicates should look populated."
        )
