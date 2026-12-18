# From Data to Rescue: The Evolution of the Grazioso Salvare Dashboard

## CS-499 Computer Science Capstone

**Author:** Annie Carolina Rosario Pena  
**Milestone:** Milestone Four - Enhancement Three
**Enhancement Categories:** Software Design and Engineering: Algorithms and Data Structures - Databases  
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

---

## Enhancement Three: Databases

### From Data Retrieval to Database Intelligence

The third and final enhancement focuses on improving the database architecture,
query performance, analytical capabilities and data management practices of
the Grazioso Salvare Animal Rescue Dashboard.

While the previous enhancements focused on software architecture and algorithmic
decision-making this enhancement focuses on how information is stored,
retrieved, processed and transformed into meaningful insights.

The objective was to move beyond traditional CRUD operations and show
how MongoDB can support efficient data retrieval, database-side analytics
and organizational decision-making.

### Enhancement Objectives

- Improve database query efficiency through strategic indexing.
- Evaluate database performance using measurable execution statistics.
- Implement MongoDB aggregation pipelines.
- Perform analytical calculations directly within the database.
- Integrate database-generated insights into the existing dashboard.
- Preserve functionality introduced during previous enhancements.
- Protect the original database during development and testing.
- Showcase database design, optimization and security practices.

### Development Database Environment

A separate MongoDB development database was created to isolate database
enhancements from the original application data.

| Component | Configuration |
|---|---|
| Database Management System | MongoDB |
| Python Database Driver | PyMongo |
| Original Database | aac |
| Development Database | aac_capstone |
| Collection | animals |
| Total Animal Records | 10,000 |
| Initial Index Count | 1 |
| Final Index Count | 5 |

The development database had a copy of the original 10,000 animal
shelter records.

This method allowed database modifications, index creation, benchmarking
and testing to be performed without modifying the original database.

Database configuration continues to be managed through environment variables
instead of hardcoded authentication credentials.

### Database Architecture

The enhanced application keeps the separation between the presentation,
business logic, algorithmic processing, analytics and database layers.

| Component | Responsibility |
|---|---|
| dashboard.py | User interface and interactive visualizations |
| database.py | Database connections and CRUD operations |
| rescue_service.py | Rescue eligibility and candidate searches |
| ranking_service.py | Weighted candidate ranking |
| analytics_service.py | MongoDB aggregation and statistical analysis |
| manage_indexes.py | Database index creation and validation |
| benchmark_database.py | Database performance evaluation |
| benchmark_ranking.py | Ranking algorithm performance evaluation |

The database analytics service was implemented as a separate component to
maintain modularity and avoid combining database aggregation logic with
dashboard presentation responsibilities.

### MongoDB Index Optimization

The original database contained only the default MongoDB `_id` index.

Even though this index supports document identification it does not directly
support the primary search patterns used by the rescue dashboard.

I implemented four additional indexes based on the application's existing
query patterns.

| Index Name | Indexed Fields | Purpose |
|---|---|---|
| _id_ | _id | MongoDB document identification |
| idx_rescue_category | animal_type, sex_upon_outcome, breed, age_upon_outcome_in_weeks | Rescue category searches |
| idx_breed_age | breed, age_upon_outcome_in_weeks | Custom breed and age searches |
| idx_age | age_upon_outcome_in_weeks | Age range searches |
| idx_animal_id | animal_id | Animal identification and candidate lookup |

I chose compound indexes to support queries involving multiple fields
while individual indexes support frequently used single-field searches.

The animal ID index is non-unique because an animal may appear in multiple
shelter outcome records.

### Database Performance Benchmarking

Database performance was evaluated before and after index creation using
the same development database and representative application queries.

The benchmarking process included:

1. Establishing the original database performance baseline.
2. Executing representative application queries.
3. Recording client-side execution times.
4. Collecting MongoDB execution statistics.
5. Creating the additional indexes.
6. Repeating the benchmark queries.
7. Comparing execution plans and documents examined.
8. Validating returned record counts.

Each benchmark query was executed five times.

Median execution times were used to reduce the influence of individual
timing variations.

### Measured Performance Results

The following results were captured from the development database containing
10,000 animal shelter records.

| Query | Before Indexing | After Indexing |
|---|---:|---:|
| Water Rescue - Median Client Time | 9.058 ms | 0.593 ms |
| Water Rescue - Documents Examined | 10,000 | 17 |
| Water Rescue - Records Returned | 17 | 17 |
| All Animal Records - Median Client Time | 50.817 ms | 36.533 ms |
| All Animal Records - Documents Examined | 10,000 | 10,000 |
| All Animal Records - Records Returned | 10,000 | 10,000 |

The Water Rescue query showed an approximately 93.45% reduction in
median client-side execution time and a 99.83% reduction in the number
of documents examined.

The indexed query used index scanning and document retrieval stages
(IXSCAN and FETCH) instead of the original collection scan (COLLSCAN).

The unrestricted All Animal Records query continued to use a collection
scan because the application requested the entire collection.

Even though its measured execution time decreased this difference cannot
be attributed directly to indexing because the execution plan continued
to use COLLSCAN.

These results show that indexes are very valuable when
queries retrieve selective subsets of a collection.

### Benchmark Evidence

The complete database benchmark results are available in:

- `benchmark_results/before_indexing.json`
- `benchmark_results/after_indexing.json`

These files contain:

- Database and collection information.
- Document counts.
- Index configurations.
- Representative benchmark queries.
- Returned record counts.
- Minimum, median and maximum client execution times.
- Median server execution times.
- Documents examined.
- Index keys examined.
- MongoDB execution stages.

The reported execution times reflect measurements obtained in the local
development environment and are not guaranteed performance results for
other environments.

### MongoDB Aggregation Pipelines

The `analytics_service.py` component introduces database-side analytical
processing using MongoDB aggregation pipelines.

Instead of retrieving every document into Python solely to calculate
summary statistics, the aggregation pipelines allow MongoDB to perform
grouping, counting, sorting and statistical calculations.

The implementation uses aggregation operators and stages including:

| Operator or Stage | Purpose |
|---|---|
| $match | Filter documents |
| $group | Group documents by shared characteristics |
| $sum | Calculate record counts |
| $avg | Calculate average values |
| $min | Identify minimum values |
| $max | Identify maximum values |
| $sort | Organize analytical results |
| $project | Structure returned analytical information |
| $ifNull | Handle missing or null category values |

The analytics service supports:

- Animal type distribution.
- Breed distribution.
- Shelter outcome distribution.
- Average animal age.
- Minimum and maximum animal age.
- Rescue category statistics.
- Matching breed identification.
- Unique breed counts.
- Collection-wide dashboard summaries.

The service also supports optional query filters for analytical operations.

### Database Intelligence Dashboard

A new Database Intelligence section was integrated into the existing
Grazioso Salvare Dashboard.

This section presents database-generated insights through summary cards,
interactive charts and rescue category statistics.

The visual design maintains the established retro Miami Sunset theme
introduced during the software engineering enhancement.

The Database Intelligence section includes:

- Total animal record count.
- Average animal age in weeks.
- Minimum animal age in weeks.
- Maximum animal age in weeks.
- Animal type distribution chart.
- Shelter outcome distribution chart.
- Water Rescue intelligence card.
- Mountain or Wilderness Rescue intelligence card.
- Disaster or Individual Tracking intelligence card.

The Database Intelligence section presents collection-wide information
independently of the candidate search filters.

This distinction allows users to evaluate the overall shelter dataset
while simultaneously exploring individual rescue candidates.

### Database Intelligence Results

The following statistics were observed during dashboard validation.

| Metric | Observed Result |
|---|---:|
| Total Animal Records | 10,000 |
| Average Animal Age | 116.1 weeks |
| Minimum Animal Age | 0.1 weeks |
| Maximum Animal Age | 1,077.2 weeks |
| Water Rescue Matching Records | 17 |
| Mountain Rescue Matching Records | 5 |
| Disaster Rescue Matching Records | 4 |

Rescue category counts represent matching shelter records rather than
necessarily unique animals.

These statistics show how database aggregation can transform
individual records into meaningful information for decision-making.

### Data Integrity and Security

Database security and data integrity were considered throughout the
enhancement process.

The following practices were maintained or implemented:

- Separate development and original databases.
- Environment-based database configuration.
- Optional database authentication.
- Database connection validation.
- Query input validation.
- Aggregation pipeline input validation.
- Exception handling for database operations.
- Logging of database operation failures.
- Proper database connection cleanup.
- Protection against empty update and delete queries.
- Preservation of the original dataset.
- Validation of document counts following index creation.

The analytics service uses application-defined aggregation pipelines.

Input type validation provides a basic defensive programming measure
but it should not be considered comprehensive protection against
malicious MongoDB query operators.

The local development configuration is intended for educational
purposes and should not be exposed directly to public networks.

A production deployment would require additional security controls,
including mandatory authentication, least-privilege database accounts,
encrypted connections and stricter query validation.

### Automated Testing and Validation

The database enhancement introduced an additional automated test suite:

`test_analytics_service.py`

The analytics test suite contains 31 tests, all of which passed.

Following the integration of Enhancement Three all four existing and
new test suites were executed to verify cumulative application functionality.

| Test Suite | Result |
|---|---|
| Database CRUD Operations | Passed |
| Rescue Service | Passed |
| Ranking Service - 29 Tests | Passed |
| Analytics Service - 31 Tests | Passed |
| Index Validation | Passed |
| Database Benchmark Validation | Passed |
| Functional Regression - 18 Checks | Passed |

The functional regression process confirmed that the database enhancement
did not introduce observed regressions in the previously tested software
engineering and ranking functionality.

### Running the Enhanced Application

The application requires Python, MongoDB, the animal shelter dataset
and the dependencies listed in `requirements.txt`.

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

Ensure that MongoDB is running and that the `aac_capstone` development
database contains the `animals` collection.

Configure the development database in PowerShell:

```powershell
$env:MONGO_DB = "aac_capstone"
```

Create and validate the database indexes:

```powershell
python .\enhanced_dashboard\manage_indexes.py
```

Launch the dashboard:

```powershell
python .\enhanced_dashboard\dashboard.py
```

Open the following address in a web browser:

http://127.0.0.1:8051/

### Running Automated Tests

From the project root directory, configure the development database:

```powershell
$env:MONGO_DB = "aac_capstone"
```

Execute the test suites:

```powershell
python .\enhanced_dashboard\test_database.py
python .\enhanced_dashboard\test_rescue_service.py
python .\enhanced_dashboard\test_ranking_service.py
python .\enhanced_dashboard\test_analytics_service.py
```

Database tests should be performed against the development database
instead of the original dataset.

The database benchmarking script is available at:

`enhanced_dashboard/benchmark_database.py`

The original before-and-after benchmark evidence should be preserved
when performing additional performance experiments.

### Technical Trade-Offs and Limitations

Database optimization requires balancing query performance, storage,
maintainability and operational requirements.

Even though the indexes improve selective read operations they also require
additional storage and maintenance during database write operations.

Creating indexes for every available field would introduce unnecessary
overhead. So indexes were selected according to the application's
existing query patterns.

Additional limitations include:

- Unrestricted queries still retrieve the entire collection.
- Benchmark results depend on hardware and database conditions.
- The dataset contains historical shelter outcome records.
- Rescue eligibility does not establish certified rescue suitability.
- Collection-wide analytics may be recalculated during dashboard updates.
- The application currently operates within a local development environment.

Potential future improvements include:

- Server-side pagination.
- Caching collection-wide analytical results.
- Consolidating analytical queries where appropriate.
- Database schema validation.
- Stricter query operator validation.
- Role-based database access.
- Production deployment with encrypted database connections.
- Performance evaluation using larger datasets.

### Course Outcome Alignment

Enhancement Three contributes to the Computer Science program outcomes
through the following demonstrated skills.

#### Outcome One: Collaborative Environments

The Database Intelligence section presents analytical information in
an accessible visual format that can support discussions and
organizational decision-making among technical and nontechnical users.

#### Outcome Two: Professional Communication

Technical documentation, benchmark evidence, database visualizations
and analytical summaries communicate database functionality and
performance results to different audiences.

#### Outcome Three: Algorithmic Principles and Design Trade-Offs

The comparison of indexed and non-indexed queries demonstrates the
evaluation of alternative technical solutions, execution efficiency
and database design trade-offs.

#### Outcome Four: Innovative Computing Solutions

MongoDB compound indexes, aggregation pipelines, statistical processing
and dashboard integration demonstrate the application of database
technologies to address practical organizational needs.

#### Outcome Five: Security Mindset

Development database isolation, environment-based configuration,
input validation, exception handling and data preservation demonstrate
consideration of security and data integrity throughout development.

### Professional Reflection

This enhancement allowed me to develop a deeper understanding of the
relationship between database design, application performance and
organizational decision-making.

One of the most valuable lessons was recognizing that retrieving the
correct information is only one part of developing an effective
application. Understanding how that information is retrieved and
processed is equally important.

Evaluating MongoDB execution plans helped me understand how database
indexes influence query performance and why optimization decisions
should be supported by measurable evidence rather than assumptions.

Implementing aggregation pipelines also showcased how databases
can perform meaningful analytical processing instead of functioning
solely as storage systems.

These skills align with my professional interests in software
engineering, technical project management and technology leadership.

Understanding database performance and architectural trade-offs allows
me to communicate technical decisions more effectively, evaluate
implementation alternatives and connect technical improvements with
organizational objectives.

## Cumulative Capstone Enhancement Summary

The Grazioso Salvare Dashboard represents the cumulative application
of three Computer Science capstone enhancement categories.

| Enhancement | Category | Primary Contribution |
|---|---|---|
| Enhancement One | Software Design and Engineering | Modular architecture, maintainability, security and user experience |
| Enhancement Two | Algorithms and Data Structures | Configurable weighted ranking, deterministic sorting and algorithm evaluation |
| Enhancement Three | Databases | Query optimization, indexing, aggregation pipelines and database intelligence |

All of these enhancements demonstrate the evolution of an existing
academic application into a more modular, analytical, maintainable
and decision-support-oriented computing solution.

The completed application shows how software engineering,
algorithmic processing and database technologies can work together
to deliver meaningful organizational value.

---

## Author

Annie Carolina Rosario Pena  
Bachelor of Science in Computer Science  
Southern New Hampshire University  

GitHub: https://github.com/anniecrosariopena

Professional ePortfolio: https://anniecrosariopena.github.io/
