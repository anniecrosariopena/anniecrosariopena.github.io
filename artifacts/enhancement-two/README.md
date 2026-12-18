# From Data to Rescue: The Evolution of the Grazioso Salvare Dashboard

## CS-499 Computer Science Capstone

**Author:** Annie Carolina Rosario Pena  
**Milestone:** Milestone Three – Enhancement Two  
**Enhancement Categories:** Software Design and Engineering; Algorithms and Data Structures  
**Original Course:** CS-340 Client/Server Development  
**Institution:** Southern New Hampshire University  

## Project Overview

The Grazioso Salvare Dashboard was originally developed for CS-340 Client/Server Development as a client/server application using Python, MongoDB and Dash. The application allows users to explore animal shelter records, identify potential search-and-rescue candidates and visualize animal data through interactive dashboard components.

For my Computer Science Capstone I revisited this project to improve its software architecture, maintainability, security, reliability, algorithmic efficiency and overall user experience.

This enhanced application shows my growth as a computer scientist and my ability to evaluate an existing solution and transform it into a more structured, adaptable and data-driven application.

## Enhancement One: Software Design and Engineering

The first enhancement introduced a modular architecture that separates the user interface, business logic and database operations into independent components.

The primary improvements include:

- Separation of dashboard, business logic and database responsibilities.
- Improved database connection management.
- Environment-based database configuration.
- Removal of hardcoded database credentials from the enhanced application.
- Improved input validation and exception handling.
- Structured logging for troubleshooting.
- Redesigned dashboard interface and visual components.
- Custom candidate search functionality.
- Side-by-side candidate comparison.
- Dedicated database and rescue service test scripts.
- Improved maintainability and adaptability for future enhancements.

## Enhancement Two: Algorithms and Data Structures

The second enhancement builds upon the modular architecture established during Enhancement One by introducing a configurable weighted ranking algorithm for rescue candidates.

The original application allowed users to identify animals that met predefined rescue requirements. However, it did not provide a mechanism for prioritizing eligible candidates according to individual preferences.

The enhanced application addresses this limitation by allowing users to rank eligible candidates based on preferred breed, preferred age and configurable scoring weights.

### Primary Improvements

- Implementation of an independent RankingService class.
- Configurable weighted candidate ranking.
- Category-specific breed and age preferences.
- Automatic calculation of complementary scoring weights.
- Validation of ranking preferences.
- Validation of candidate eligibility.
- Deterministic sorting and tie-breaking.
- Sequential ranking positions.
- Individual breed and age scores.
- Human-readable score explanations.
- Integration of ranking controls into the existing dashboard.
- Automated ranking unit tests.
- Performance benchmarking across multiple dataset sizes.
- Preservation of the original application functionality.

## Rescue Candidate Ranking Methodology

The ranking process is divided into two stages.

### Stage One: Candidate Eligibility

Candidates must first satisfy the predefined requirements associated with the selected rescue category.

The supported rescue categories are:

- Water Rescue
- Mountain or Wilderness Rescue
- Disaster or Individual Tracking

Eligibility is determined using animal type, breed, sex and age requirements.

Candidates containing missing or invalid required information are excluded from the ranking process.

The All Animals category remains available for general data exploration without candidate ranking.

### Stage Two: Weighted Preference Scoring

Eligible candidates are evaluated according to the preferences selected by the user.

The default scoring configuration is:

| Scoring Factor | Default Weight |
|---|---:|
| Preferred Breed | 60% |
| Preferred Age | 40% |
| Total | 100% |

Users can adjust the breed weight between 0% and 100%. The age weight is automatically calculated to ensure that the combined weights always equal 100%.

### Scoring Formula

The age weight is calculated as follows:

```text
Age Weight = 100 - Breed Weight
```

The breed score is calculated as follows:

```text
If Candidate Breed = Preferred Breed:
    Breed Score = Breed Weight

Otherwise:
    Breed Score = 0
```

The age score is calculated using the distance between the candidate's age and the preferred age:

```text
Age Range = Maximum Category Age - Minimum Category Age

Age Difference = Absolute Value of
                 (Candidate Age - Preferred Age)

Age Score = Age Weight *
            max(0, 1 - Age Difference / Age Range)
```

The final preference score is calculated as follows:

```text
Total Score = Breed Score + Age Score
```

The maximum possible preference score is 100.

A higher score indicates closer alignment with the user's selected preferences.

### Scoring Example

The following example uses Water Rescue preferences:

- Preferred breed: Newfoundland
- Preferred age: 80 weeks
- Breed weight: 60%
- Age weight: 40%

| Candidate Breed | Age (Weeks) | Breed Score | Age Score | Total Score |
|---|---:|---:|---:|---:|
| Newfoundland | 80 | 60 | 40 | 100 |
| Newfoundland | 106 | 60 | 32 | 92 |
| Labrador Retriever Mix | 80 | 0 | 40 | 40 |
| Labrador Retriever Mix | 106 | 0 | 32 | 32 |

These examples assume that all candidates satisfy the remaining eligibility requirements for Water Rescue.

### Sorting and Tie-Breaking

Candidates are sorted according to the following priorities:

1. Total preference score in descending order.
2. Animal ID in ascending order when scores are equal.
3. MongoDB record identifier when scores and animal IDs are equal.

When all sorting keys are identical, Python's stable sorting behavior preserves the original relative order.

Sequential ranking positions are assigned after sorting.

This approach provides consistent ranking results while preserving individual shelter outcome records, including records that share the same animal identifier.

The ranking process creates copies of candidate records rather than modifying the original records.

### Responsible Use of Ranking Results

The ranking algorithm measures alignment with user-selected preferences. It does not provide a scientifically validated assessment of an animal's ability to perform search-and-rescue activities.

The scores are intended to support preliminary candidate exploration and organizational decision-making rather than replace professional animal evaluations.

## Data Structures

Several data structures were selected to support the ranking process.

| Data Structure | Purpose |
|---|---|
| Dictionaries | Store rescue criteria, candidate records, preferences and individual scoring results. |
| Lists | Store retrieved candidate records and ranked results. |
| Tuples | Provide multiple sorting criteria for deterministic tie-breaking. |

Dictionaries provide a structured representation of candidate attributes and scoring information.

Lists allow the algorithm to process collections of candidate records and maintain an ordered collection of ranked results.

Tuples support sorting by multiple criteria without requiring separate sorting operations for each ranking factor.

## Algorithm Complexity

The ranking algorithm performs candidate validation, weighted scoring, sorting and ranking position assignment.

| Operation | Time Complexity |
|---|---|
| Preference validation | O(1) |
| Candidate validation and scoring | O(n) |
| Candidate sorting | O(n log n) worst case |
| Ranking position assignment | O(n) |
| Overall ranking algorithm | O(n log n) worst case |
| Additional space complexity | O(n) |

The analysis assumes fixed-size candidate records and a fixed number of rescue criteria and scoring factors.

The sorting operation represents the dominant computational cost as the number of candidates increases.

Additional space is required because the algorithm creates a separate collection of ranked candidate records instead of modifying the original dataset.

This analysis applies to the ranking algorithm and does not include database retrieval, network communication or dashboard rendering.

## Performance Benchmarking

A dedicated performance benchmark was developed to evaluate the ranking algorithm across multiple dataset sizes.

The benchmark uses reproducible synthetic Water Rescue candidate records generated with a fixed random seed.

Each dataset is evaluated five times using Python's time.perf_counter() function.

The benchmark records minimum, median and maximum execution times in milliseconds.

Dataset generation and result validation are performed outside the measured execution interval.

### Benchmark Configuration

| Configuration | Value |
|---|---|
| Programming Language | Python 3.13.7 |
| Rescue Category | Water Rescue |
| Preferred Breed | Newfoundland |
| Preferred Age | 80 weeks |
| Breed Weight | 60% |
| Age Weight | 40% |
| Repetitions per Dataset | 5 |
| Random Seed | 42 |
| Dataset Type | Synthetic eligible candidate records |
| Measurement Unit | Milliseconds |

### Benchmark Results

| Candidate Records | Minimum (ms) | Median (ms) | Maximum (ms) |
|---:|---:|---:|---:|
| 100 | 0.232 | 0.248 | 0.306 |
| 1,000 | 2.452 | 2.532 | 2.993 |
| 5,000 | 14.049 | 15.749 | 17.528 |
| 10,000 | 37.401 | 38.683 | 39.347 |
| 50,000 | 222.537 | 230.339 | 237.356 |

### Performance Analysis

The benchmark results demonstrate that the ranking algorithm successfully processed all five dataset sizes while maintaining correct ranking positions, descending score order and valid scoring boundaries.

The algorithm processed 10,000 synthetic candidate records in approximately 38.683 milliseconds using the median execution time.

For the largest dataset containing 50,000 candidate records, the median execution time was approximately 230.339 milliseconds.

All five measured runs for the largest dataset completed in less than one-quarter of a second.

The increase in execution time as the dataset grows is consistent with the expected computational cost of processing and sorting larger collections.

These measurements provide practical evidence of the algorithm's performance under the tested conditions. They do not independently prove its theoretical time complexity.

Execution times may vary depending on hardware, operating system, available memory, dataset characteristics and other running processes.

The benchmark does not measure MongoDB retrieval or dashboard rendering performance.

## Project Structure

```text
Enhanced_Artifact/
├── enhanced_dashboard/
│   ├── assets/
│   │   ├── all-animals.svg
│   │   ├── dashboard.css
│   │   ├── disaster-rescue.svg
│   │   ├── map-marker.svg
│   │   ├── mountain-rescue.svg
│   │   ├── retro-footer.svg
│   │   ├── sunset-banner.svg
│   │   └── water-rescue.svg
│   ├── benchmark_ranking.py
│   ├── dashboard.py
│   ├── database.py
│   ├── ranking_service.py
│   ├── rescue_service.py
│   ├── test_database.py
│   ├── test_ranking_service.py
│   └── test_rescue_service.py
├── .gitignore
├── aac_shelter_outcomes.csv
├── GraziosoSalvareLogo.png
├── README.md
└── requirements.txt
```

## Application Architecture

The application is organized into three primary layers.

### Presentation Layer

The dashboard.py file manages the user interface, interactive dashboard components, visualizations and user interactions.

Enhancement Two extends this layer by introducing ranking controls, preference configuration and additional ranking columns within the animal records table.

### Business Logic Layer

The rescue_service.py file manages rescue-related business rules, filtering logic and the processing of animal records.

The ranking_service.py file manages preference validation, candidate eligibility validation, weighted scoring, sorting, tie-breaking and ranking position assignment.

Separating the ranking algorithm from the dashboard allows the ranking functionality to be independently tested and maintained.

### Data Access Layer

The database.py file manages MongoDB connections and CRUD operations, including configuration validation, connection verification, exception handling and logging.

The ranking algorithm processes retrieved candidate records without writing ranking scores to MongoDB.

This separation reduces dependencies between application components and makes the application easier to maintain, test and extend.

## Technologies Used

- Python
- MongoDB
- PyMongo
- Dash
- Dash Leaflet
- Plotly
- Pandas
- CSS
- SVG
- PyCharm
- Python unittest
- Python time
- Python statistics
- Python random
- Python math

Enhancement Two uses Python standard library modules and does not introduce additional third-party package requirements.

## Installation and Setup

### 1. Prerequisites

- Python 3.13 (development environment)
- MongoDB installed and running
- MongoDB Database Tools for importing the CSV dataset
- PowerShell or another compatible terminal

### 2. Create a Virtual Environment

Open a terminal in the Enhanced_Artifact directory.

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure the Database

The application uses the aac MongoDB database and the animals collection by default.

If the dataset has not already been imported, use the following command for a local MongoDB instance without authentication:

```powershell
mongoimport --host localhost --port 27017 --db aac --collection animals --type csv --headerline --file aac_shelter_outcomes.csv
```

Import the dataset only if the collection has not already been populated to avoid duplicate records.

For authenticated MongoDB instances, configure the appropriate authentication options when importing the dataset.

### 5. Configure Environment Variables

The enhanced application supports the following environment variables:

| Variable | Default Value | Purpose |
|---|---|---|
| MONGO_HOST | localhost | MongoDB server address |
| MONGO_PORT | 27017 | MongoDB server port |
| MONGO_DB | aac | Database name |
| MONGO_COLLECTION | animals | Collection name |
| MONGO_USERNAME | None | MongoDB username |
| MONGO_PASSWORD | None | MongoDB password |
| MONGO_AUTH_SOURCE | admin | Authentication database |

The default configuration can be used with a local MongoDB instance that does not require authentication.

For an authenticated MongoDB instance, configure the required environment variables before launching the application.

Example PowerShell configuration:

```powershell
$env:MONGO_HOST = "localhost"
$env:MONGO_PORT = "27017"
$env:MONGO_DB = "aac"
$env:MONGO_COLLECTION = "animals"
$env:MONGO_USERNAME = "your_username"
$env:MONGO_PASSWORD = "your_password"
$env:MONGO_AUTH_SOURCE = "admin"
```

The username and password shown above are placeholders. Actual credentials should never be stored in source code or committed to version control.

Both username and password must be provided together when authentication is required.

## Running the Application

From the Enhanced_Artifact directory, execute:

```powershell
python .\enhanced_dashboard\dashboard.py
```

Open the following local application URL using a web browser:

```text
http://127.0.0.1:8051/
```

To stop the application, return to the terminal and press Ctrl+C.

## Using the Candidate Ranking Feature

1. Launch the dashboard.
2. Select a supported rescue category.
3. Enable candidate ranking.
4. Select a preferred breed.
5. Enter a preferred age within the selected category's age requirements.
6. Adjust the breed weight using the slider.
7. Review the automatically calculated age weight.
8. Apply any additional custom search filters if desired.
9. Click Search Candidates.
10. Review the ranked results in the animal records table.

The ranking results include:

- Rank
- Preference Score
- Breed Score
- Age Score
- Score Explanation

Users can modify their preferences and execute another search to recalculate the ranking results.

To return to the original filtering functionality, disable candidate ranking and click Search Candidates.

The Reset Filters button returns the application to general animal record exploration.

## Testing

Dedicated test scripts are included to evaluate database operations, rescue service functionality and the candidate ranking algorithm.

### Database Testing

```powershell
python .\enhanced_dashboard\test_database.py
```

### Rescue Service Testing

```powershell
python .\enhanced_dashboard\test_rescue_service.py
```

Use a separate development or testing database containing the required dataset when executing tests that perform CRUD operations.

### Ranking Algorithm Testing

```powershell
python .\enhanced_dashboard\test_ranking_service.py
```

The ranking test suite contains 29 automated unit tests using synthetic candidate records.

The tests evaluate functionality such as:

- Valid ranking preferences.
- Invalid rescue categories.
- Invalid preferred breeds.
- Invalid age values.
- Invalid scoring weights.
- Candidate eligibility.
- Weighted scoring accuracy.
- Empty candidate collections.
- Sorting and tie-breaking.
- Sequential ranking positions.
- Score explanations.
- Preservation of original candidate records.

The ranking unit tests do not require a running MongoDB instance.

### Performance Benchmark Testing

```powershell
python .\enhanced_dashboard\benchmark_ranking.py
```

The benchmark evaluates five dataset sizes with five repetitions per dataset.

It also validates the number of ranked records, ranking positions, scoring boundaries and descending score order.

### Automated Testing Results

| Test Suite | Result |
|---|---|
| Database tests | Passed |
| Rescue service tests | Passed |
| Ranking algorithm unit tests | 29 of 29 passed |
| Performance benchmark validations | Passed |

## Manual Functionality Testing

Manual testing was performed to verify the integration of the ranking algorithm into the existing dashboard.

### Ranking Functionality Verification

| Test | Result |
|---|---|
| Ranking results populate after searching | Passed |
| Scoring weights update and recalculate results | Passed |
| Preferred age changes update scores | Passed |
| Disabling ranking clears ranking results | Passed |
| Reset Filters restores general exploration | Passed |

### Regression Testing

Regression testing was performed to ensure that the second enhancement did not negatively affect the original application functionality.

| Functionality | Result |
|---|---|
| Water Rescue filter | Passed |
| Mountain or Wilderness Rescue filter | Passed |
| Disaster or Individual Tracking filter | Passed |
| All Animals filter | Passed |
| Custom breed search | Passed |
| Custom age range search | Passed |
| Reset Filters button | Passed |
| Side-by-side candidate comparison | Passed |
| Breed distribution chart updates | Passed |
| Interactive geolocation map updates | Passed |

All ten manual regression tests passed.

The database, rescue service and ranking algorithm test suites were also successfully executed following the dashboard integration.

## Security Considerations

Security was a very important consideration throughout the enhancement process.

The enhanced application uses environment variables instead of hardcoded database credentials, validates authentication configuration, verifies database connectivity and implements structured exception handling.

The ranking algorithm introduces additional defensive programming practices by validating user preferences and candidate information before calculating scores.

Invalid candidate records are excluded from ranking calculations.

The algorithm does not modify original candidate records or persist calculated ranking scores to the database.

The included .gitignore file excludes sensitive environment files, virtual environments, generated Python files, notebook checkpoints, IDE configuration files and log files from version control.

Actual database credentials are not required to be included in the submitted source code.

## Current Limitations

Although the enhanced application introduces configurable candidate ranking, several opportunities for improvement remain:

- Ranking preferences currently focus on breed and age.
- Preference scores do not represent certified rescue suitability.
- Ranking columns remain visible when ranking is disabled.
- Additional interface contrast and accessibility improvements are planned.
- Native table sorting may change the displayed order independently of the calculated ranking positions.
- The performance benchmark evaluates synthetic candidate records rather than complete end-to-end application performance.
- Database retrieval and query optimization remain part of the next enhancement.

These limitations provide opportunities for continued refinement during the remaining stages of the Computer Science Capstone.

## Computer Science Program Outcomes

Enhancement Two primarily supports the following program outcomes:

### Outcome Three

Design and evaluate computing solutions using algorithmic principles and computer science standards while considering design trade-offs.

This outcome is demonstrated through the development of a weighted ranking algorithm, the selection of appropriate data structures, deterministic sorting, complexity analysis and performance benchmarking.

### Outcome Four

Demonstrate the use of well-founded and innovative techniques, skills and tools to implement computing solutions that provide value.

This outcome is shown through configurable candidate ranking, modular algorithm development, automated testing and integration into an existing application.

The enhancement also supports professional technical communication and defensive programming through documentation, validation and responsible interpretation of ranking results.

## Future Enhancements

The next major enhancement will focus on the Databases category of the Computer Science Capstone.

Planned improvements include:

- Advanced MongoDB aggregation operations.
- Database-level analytical processing.
- MongoDB indexing strategies.
- Query execution plan evaluation.
- Database performance benchmarking.
- Continued database security and validation improvements.
- Integration of database improvements into the existing application architecture.

Additional dashboard polishing and accessibility improvements are also planned before the final ePortfolio submission.

## Professional Development

This project represents my continued growth in software engineering, application architecture, database integration, algorithm design, data structures, defensive programming and technical problem-solving.

Revisiting an existing application has allowed me to apply additional knowledge gained throughout my Computer Science degree while developing a solution that is more maintainable, adaptable and aligned with professional software development practices.

Enhancement Two also strengthened my understanding of the importance of evaluating how a solution performs rather than focusing exclusively on whether it works.

Developing a configurable ranking algorithm required me to consider the relationship between business requirements, mathematical scoring, data structures, computational efficiency and the user experience.

These skills are actually very valuable to my professional goals because I am interested in combining software engineering, technical project management and technology leadership.

Understanding both the technical implementation and the business purpose of a solution allows me to better communicate technical decisions, evaluate trade-offs and support organizational decision-making.

## Author

Annie Carolina Rosario Pena  
Bachelor of Science in Computer Science  
Southern New Hampshire University  

GitHub: https://github.com/anniecrosariopena

Professional ePortfolio: https://anniecrosariopena.github.io/
