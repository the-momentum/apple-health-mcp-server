from pathlib import Path

from scripts.xml_exporter import XMLExporter

# ElementTree.iterparse reads the file 16 KiB at a time.
READ_SIZE = 16 * 1024

HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<HealthData locale="en_US">\n'
RECORD = (
    ' <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Watch" unit="count/min"'
    ' creationDate="2026-01-01 06:00:00 -0500" startDate="2026-01-01 06:00:00 -0500"'
    ' endDate="2026-01-01 06:00:00 -0500" value="60"/>\n'
)
WORKOUT = (
    ' <Workout workoutActivityType="HKWorkoutActivityTypeRunning" duration="30" durationUnit="min"'
    ' sourceName="Watch" creationDate="2026-01-01 07:30:00 -0500"'
    ' startDate="2026-01-01 07:00:00 -0500" endDate="2026-01-01 07:30:00 -0500">\n'
)
DATES = 'startDate="2026-01-01 07:00:00 -0500" endDate="2026-01-01 07:30:00 -0500"'
STATS = (
    f'  <WorkoutStatistics type="HKQuantityTypeIdentifierActiveEnergyBurned" {DATES}'
    ' sum="312.5" unit="kcal"/>\n'
    f'  <WorkoutStatistics type="HKQuantityTypeIdentifierDistanceWalkingRunning" {DATES}'
    ' sum="5.2" unit="km"/>\n'
    " </Workout>\n</HealthData>\n"
)


def write_export(path: Path) -> None:
    """One Workout whose start tag ends just before the first read boundary, so its
    WorkoutStatistics are only parsed after the Workout's start event is handed out."""
    room = READ_SIZE - len(HEAD) - len(WORKOUT) - 10
    padding = room - (room // len(RECORD)) * len(RECORD)
    path.write_text(HEAD + RECORD * (room // len(RECORD)) + " " * padding + WORKOUT + STATS)


def test_workout_statistics_after_a_read_boundary_are_kept(tmp_path: Path) -> None:
    exporter = XMLExporter()
    exporter.xml_path = tmp_path / "export.xml"
    write_export(exporter.xml_path)

    stats = [
        df
        for df in exporter.parse_xml()
        if list(df.columns) == list(XMLExporter.WORKOUT_STATS_COLUMNS)
    ]

    assert sum(len(df) for df in stats) == 2
    assert sorted(float(s) for df in stats for s in df["sum"]) == [5.2, 312.5]
