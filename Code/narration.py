"""Voice-over script for "Eigenvalues and Eigenvectors: the directions a matrix won't turn".

Each scene is a list of narration segments ("cues"). The animation code in
scenes.py starts the visuals for segment i when segment i begins to be
spoken, using the time slots computed in timing.py. Read this script as your
voice-over (a timestamped copy is in Script_with_timestamps.pdf).
"""

NARRATION = {
    "S0_Title": [
        "In this video, we'll find the special directions that a matrix does not turn: its eigenvectors, "
        "and the eigenvalues that tell us how much they stretch.",
    ],
    "S1_Hook": [
        "Here is a matrix A, with rows four, one and two, three. Let's apply it to a whole fan of vectors, "
        "each drawn on its own faint line through the origin.",
        "Watch what happens. Almost every vector gets knocked off its line: it turns as well as stretches.",
        "But two directions are special. Vectors along them stay exactly on their own line. "
        "Which directions are these, and how much do they stretch? "
        "That is the question of eigenvectors and eigenvalues.",
    ],
    "S2_Concept": [
        "A nonzero vector v is an eigenvector of a square matrix A if A v equals lambda times v, "
        "for some number lambda. The number lambda is the eigenvalue.",
        "In words: A does not change the line that v lies on. It only scales v by lambda.",
        "The value of lambda says how. Bigger than one stretches, between zero and one shrinks, "
        "a negative value flips the vector around, and zero squashes it to the origin.",
        "By the end, you'll be able to find the eigenvalues and eigenvectors of a two by two matrix, "
        "check them by substitution, and explain what they tell us about the transformation.",
    ],
    "S3_Intuition": [
        "Let's look at the whole plane. Here are two lines through the origin: "
        "one along one, one, and one along one, minus two.",
        "Now apply A. The grid tilts and stretches, but each of these two lines lands back on itself.",
        "The vector one, one becomes five, five: five times longer, same direction. "
        "The vector one, minus two becomes two, minus four: twice as long. "
        "Meanwhile one, zero goes to four, two, and leaves its line completely.",
        "So the eigenvectors are the directions the transformation leaves in place, "
        "and the eigenvalues, five and two, are the stretch factors along them.",
    ],
    "S4_Example": [
        "How do we find them without guessing? Start from A v equals lambda v, and move everything to one side: "
        "A minus lambda I, times v, equals zero.",
        "We need a nonzero v, so the matrix A minus lambda I must squash some direction down to zero. "
        "That happens exactly when its determinant is zero.",
        "The determinant is four minus lambda, times three minus lambda, minus two. "
        "That simplifies to lambda squared minus seven lambda plus ten, "
        "which factors as lambda minus five, times lambda minus two. So the eigenvalues are five and two.",
        "For lambda equals five, A minus five I has first row minus one, one, so y equals x, and v is one, one. "
        "For lambda equals two, the first row is two, one, so y equals minus two x, and v is one, minus two.",
        "Check by substitution: A times one, one is five, five, and A times one, minus two is two, minus four. "
        "Both are exact multiples.",
    ],
    "S5_Meaning": [
        "Two quick checks. The eigenvalues add up to the trace of A, four plus three, which is seven. "
        "And they multiply to the determinant, twelve minus two, which is ten.",
        "Eigenvectors also make A easy to apply. The vector three, zero is two times one, one, "
        "plus one times one, minus two. Applying A just multiplies each part by its eigenvalue: "
        "ten, ten, plus two, minus four, which is twelve, six.",
        "Apply A again and again, and the part along one, one grows like five to the n, "
        "much faster than two to the n. So the direction swings toward the dominant eigenvector. "
        "This idea predicts the long-term behaviour of many systems.",
        "And not every matrix has real eigenvectors. A rotation by ninety degrees turns every vector, "
        "so no direction stays on its own line.",
    ],
    "S6_Summary": [
        "To summarize. One: an eigenvector keeps its line, A v equals lambda v, and the eigenvalue is its stretch factor. "
        "Two: eigenvalues solve the equation determinant of A minus lambda I equals zero, "
        "and each eigenvector solves A minus lambda I times v equals zero. "
        "Three: along eigenvectors, A just scales, which explains its long-term behaviour.",
        "Thanks for watching!",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
