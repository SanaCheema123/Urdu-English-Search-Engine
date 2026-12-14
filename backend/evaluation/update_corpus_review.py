
import pandas as pd
from pathlib import Path

# CSV file location
csv_path = Path(
    "backend/evaluation/benchmark/corpus_review_report.csv"
)

# Read CSV with correct column data types
df = pd.read_csv(
    csv_path,
    dtype={
        "pair_id": str,
        "topic_id": str,
        "semantic_relevance": str,
        "final_decision": str,
        "reviewer_notes": str
    }
)

# Replace missing reviewer notes with empty strings
df["reviewer_notes"] = df["reviewer_notes"].fillna("").astype(str)

# Manually reviewed corpus decisions
reviews = {
    "wiki_artificial_intelligence": (
        "RELEVANT",
        "KEEP",
        "Both articles discuss AI definition, human intelligence simulation, "
        "learning, reasoning, machine learning and history. Coverage and "
        "structure differ."
    ),

    "wiki_education": (
        "RELEVANT",
        "KEEP",
        "Both articles discuss education definitions, knowledge transfer, "
        "formal and informal education, educational levels and learning methods."
    ),

    "wiki_health": (
        "RELEVANT",
        "KEEP",
        "Both articles discuss human health, physical and mental well-being, "
        "diseases and healthy lifestyle. English focuses more on health "
        "determinants and healthcare, while Urdu emphasizes diseases, diet, "
        "sleep, exercise and hygiene."
    ),

    "wiki_renewable_energy": (
        "RELEVANT",
        "KEEP",
        "Both articles cover renewable energy definitions, natural resources, "
        "solar, wind, hydropower, biomass, electricity generation and global "
        "growth. They have strong topic alignment but differ in detailed "
        "coverage and structure."
    ),

    "wiki_water": (
        "PARTIAL",
        "KEEP",
        "Both articles discuss water definition, H2O chemical formula, "
        "physical properties and importance for living organisms. Urdu article "
        "is substantially shorter and lacks much of the English article's "
        "coverage, including water cycle and economic importance."
    ),

    "wiki_biology": (
        "RELEVANT",
        "KEEP",
        "Both articles explain biology as the scientific study of life and "
        "living organisms. They cover cells, heredity, evolution, energy "
        "processes and biological research. English emphasizes molecular "
        "biology and modern applications, while Urdu provides additional "
        "detail on biological concepts and zoological sub-disciplines."
    ),

    "wiki_energy": (
        "RELEVANT",
        "KEEP",
        "Both articles explain energy as the capacity to do work, kinetic and "
        "potential energy, conservation of energy and the SI unit joule. "
        "English covers additional energy forms, while Urdu provides detailed "
        "explanations and examples of kinetic and potential energy."
    ),

    "wiki_science": (
        "RELEVANT",
        "KEEP",
        "Both articles cover the definition of science, scientific method, "
        "major branches of science, and history of scientific development. "
        "They show strong topical alignment, although some explanations "
        "and details differ."
    ),

    "wiki_computer": (
        "RELEVANT",
        "KEEP",
        "Both articles cover computer definitions, programming, hardware "
        "and software, computer applications, networks and the historical "
        "development of computing technology. They show strong topical "
        "alignment, although some details and coverage differ."
    ),

    "wiki_internet": (
        "RELEVANT",
        "KEEP",
        "Both articles explain the Internet as a global network of "
        "interconnected computer networks. They cover Internet protocols, "
        "packet switching, the World Wide Web, email, file sharing and "
        "historical development. English provides broader coverage of "
        "modern applications, while Urdu explains the difference between "
        "the Internet and the Web."
    ),

    "wiki_solar_energy": (
        "PARTIAL",
        "REMOVE",
        "The English article focuses specifically on solar energy, including "
        "solar technologies, photovoltaic systems and solar potential. "
        "The Urdu article discusses energy resources broadly, including "
        "fossil fuels, nuclear, wind, hydro and geothermal energy, with only "
        "brief references to solar energy. Topic overlap is limited, so this "
        "pair is unsuitable for the aligned Solar Energy evaluation benchmark."
    ),

    "wiki_agriculture": (
        "RELEVANT",
        "KEEP",
        "Both articles cover agriculture, crop cultivation, livestock farming, "
        "agricultural history, industrial farming and major agricultural "
        "products such as food, fibres, fuels and raw materials. They show "
        "strong topical alignment, although their detailed coverage differs."
    ),

    "wiki_history": (
        "PARTIAL",
        "KEEP",
        "Both articles discuss history as the study and interpretation of "
        "the human past. They cover historical research, historians, past "
        "events and historical perspectives. English focuses more on "
        "academic methods and branches, while Urdu emphasizes the importance "
        "of history and different historical theories. Topic alignment is "
        "present, but detailed coverage differs."
    )
}

# Validate CSV records
if len(df) != 13:
    raise ValueError(
        f"Expected 13 records, but found {len(df)}"
    )

if df["pair_id"].duplicated().any():
    raise ValueError("Duplicate pair IDs found in CSV")

if set(df["pair_id"]) != set(reviews):
    raise ValueError("CSV pair IDs do not match review records")

# Update review information
for pair_id, (relevance, decision, notes) in reviews.items():

    mask = df["pair_id"] == pair_id

    df.loc[mask, "semantic_relevance"] = relevance
    df.loc[mask, "final_decision"] = decision
    df.loc[mask, "reviewer_notes"] = notes

# Save updated CSV
df.to_csv(
    csv_path,
    index=False,
    encoding="utf-8-sig"
)

# Display final summary
print("=" * 55)
print("CORPUS REVIEW CSV UPDATED SUCCESSFULLY")
print("=" * 55)

print("\nFinal decisions:")
print(df["final_decision"].value_counts().to_string())

print("\nSemantic relevance:")
print(df["semantic_relevance"].value_counts().to_string())

print("\nPending reviews:",
      (df["final_decision"] == "PENDING_REVIEW").sum())

print("Total records:", len(df))

print("\nDuplicate pair IDs:",
      df["pair_id"].duplicated().sum())

print("\nReview status:",
      "PASS" if (
          len(df) == 13
          and (df["final_decision"] == "PENDING_REVIEW").sum() == 0
          and df["pair_id"].is_unique
      ) else "CHECK REQUIRED")

print("=" * 55)
