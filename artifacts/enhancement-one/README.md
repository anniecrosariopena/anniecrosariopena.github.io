# \# From Data to Rescue: The Evolution of the Grazioso Salvare Dashboard

# 

# \## CS-499 Computer Science Capstone

# \*\*Author:\*\* Annie Carolina Rosario Pena  

# \*\*Milestone Two:\*\* Enhancement One – Software Design and Engineering  

# \*\*Original Course:\*\* CS-340 Client/Server Development  

# \*\*Institution:\*\* Southern New Hampshire University

# 

# \## Project Overview

# 

# The Grazioso Salvare Dashboard was originally developed for CS-340 Client/Server Development as a client/server application using Python, MongoDB and Dash. The application allows users to explore animal shelter records, identify potential search-and-rescue candidates and visualize animal data through interactive dashboard components.

# 

# For my Computer Science Capstone I revisited this project to improve its software architecture, maintainability, security, reliability and the entire user experience. The enhanced application shows my growth as a computer scientist and my ability to evaluate an existing solution and transform it into a more structured and adaptable application.

# 

# \## Software Design and Engineering Enhancement

# 

# The enhanced application introduces a modular architecture that separates the user interface, business logic and database operations into independent components.

# 

# The primary improvements include:

# 

# \- Separation of dashboard, business logic and database responsibilities.

# \- Improved database connection management.

# \- Environment-based database configuration.

# \- Removal of hardcoded database credentials from the enhanced application.

# \- Improved input validation and exception handling.

# \- Structured logging for troubleshooting.

# \- Redesigned dashboard interface and visual components.

# \- Dedicated database and rescue service test scripts.

# \- Improved maintainability and adaptability for future enhancements.

# 

# \## Project Structure

# 

# ```text

# Enhanced\_Artifact/

# ├── enhanced\_dashboard/

# │   ├── assets/

# │   │   ├── all-animals.svg

# │   │   ├── dashboard.css

# │   │   ├── disaster-rescue.svg

# │   │   ├── map-marker.svg

# │   │   ├── mountain-rescue.svg

# │   │   ├── retro-footer.svg

# │   │   ├── sunset-banner.svg

# │   │   └── water-rescue.svg

# │   ├── dashboard.py

# │   ├── database.py

# │   ├── rescue\_service.py

# │   ├── test\_database.py

# │   └── test\_rescue\_service.py

# ├── .gitignore

# ├── aac\_shelter\_outcomes.csv

# ├── GraziosoSalvareLogo.png

# ├── README.md

# └── requirements.txt

# ```

# 

# \## Application Architecture

# 

# The application is organized into three primary layers:

# 

# \### Presentation Layer

# 

# The `dashboard.py` file manages the user interface, interactive dashboard components, visualizations and user interactions.

# 

# \### Business Logic Layer

# 

# The `rescue\_service.py` file manages rescue-related business rules, filtering logic and the processing of animal records.

# 

# \### Data Access Layer

# 

# The `database.py` file manages MongoDB connections and CRUD operations, including configuration validation, connection verification, exception handling and logging.

# 

# This separation reduces dependencies between application components and makes the application easier to maintain, test and extend.

# 

# \## Technologies Used

# 

# \- Python

# \- MongoDB

# \- PyMongo

# \- Dash

# \- Dash Leaflet

# \- Plotly

# \- Pandas

# \- CSS

# \- SVG

# \- PyCharm

# 

# \## Installation and Setup

# 

# \### 1. Prerequisites

# 

# \- Python 3.13 (development environment)

# \- MongoDB installed and running

# \- MongoDB Database Tools for importing the CSV dataset

# \- PowerShell or another compatible terminal

# 

# \### 2. Create a Virtual Environment

# 

# Open a terminal in the `Enhanced\_Artifact` directory.

# 

# ```powershell

# python -m venv .venv

# ```

# 

# Activate the virtual environment:

# 

# ```powershell

# .\\.venv\\Scripts\\Activate.ps1

# ```

# 

# \### 3. Install Dependencies

# 

# ```powershell

# python -m pip install -r requirements.txt

# ```

# 

# \### 4. Configure the Database

# 

# The application uses the `aac` MongoDB database and the `animals` collection by default.

# 

# If the dataset has not already been imported use the following command for a local MongoDB instance without authentication:

# 

# ```powershell

# mongoimport --host localhost --port 27017 --db aac --collection animals --type csv --headerline --file aac\_shelter\_outcomes.csv

# ```

# 

# Import the dataset only if the collection has not already been populated to avoid duplicate records.

# 

# For authenticated MongoDB instances, configure the appropriate authentication options when importing the dataset.

# 

# \### 5. Configure Environment Variables

# 

# The enhanced application supports the following environment variables:

# 

# | Variable | Default Value | Purpose |

# |---|---|---|

# | MONGO\_HOST | localhost | MongoDB server address |

# | MONGO\_PORT | 27017 | MongoDB server port |

# | MONGO\_DB | aac | Database name |

# | MONGO\_COLLECTION | animals | Collection name |

# | MONGO\_USERNAME | None | MongoDB username |

# | MONGO\_PASSWORD | None | MongoDB password |

# | MONGO\_AUTH\_SOURCE | admin | Authentication database |

# 

# The default configuration can be used with a local MongoDB instance that does not require authentication.

# 

# For an authenticated MongoDB instance, configure the required environment variables before launching the application.

# 

# Example PowerShell configuration:

# 

# ```powershell

# $env:MONGO\_HOST = "localhost"

# $env:MONGO\_PORT = "27017"

# $env:MONGO\_DB = "aac"

# $env:MONGO\_COLLECTION = "animals"

# $env:MONGO\_USERNAME = "your\_username"

# $env:MONGO\_PASSWORD = "your\_password"

# $env:MONGO\_AUTH\_SOURCE = "admin"

# ```

# 

# The username and password shown above are placeholders. Actual credentials should never be stored in source code or committed to version control.

# 

# Both username and password must be provided together when authentication is required.

# 

# \## Running the Application

# 

# From the `Enhanced\_Artifact` directory, execute:

# 

# ```powershell

# python .\\enhanced\_dashboard\\dashboard.py

# ```

# 

# Open the local application URL displayed in the terminal using a web browser.

# 

# \## Testing

# 

# Dedicated test scripts are included to evaluate database operations and rescue service functionality.

# 

# Run the database test script:

# 

# ```powershell

# python .\\enhanced\_dashboard\\test\_database.py

# ```

# 

# Run the rescue service test script:

# 

# ```powershell

# python .\\enhanced\_dashboard\\test\_rescue\_service.py

# ```

# 

# Use a separate development or testing database containing the required dataset when executing tests that perform CRUD operations.

# 

# \## Security Considerations

# 

# Security was a very important consideration throughout the enhancement process. The enhanced application uses environment variables instead of hardcoded database credentials, validates authentication configuration, verifies database connectivity and implements structured exception handling.

# 

# The included `.gitignore` file excludes sensitive environment files, virtual environments, generated Python files, notebook checkpoints, IDE configuration files and log files from version control.

# 

# Actual database credentials are not required to be included in the submitted source code.

# 

# \## Future Enhancements

# 

# Additional enhancements are planned for the rest of the following Computer Science Capstone categories:

# 

# \- Algorithms and Data Structures: Implementing a weighted rescue candidate ranking system and evaluating algorithmic efficiency.

# \- Databases: Implementing advanced MongoDB aggregation operations, indexing strategies and database performance evaluation.

# 

# \## Professional Development

# 

# This project represents my continued growth in software engineering, application architecture, database integration, defensive programming and technical problem-solving.

# 

# Revisiting an existing application has allowed me to apply additional knowledge gained throughout my Computer Science degree while developing a solution that is more maintainable, adaptable and aligned with professional software development practices.

# 

# \## Author

# 

# Annie Carolina Rosario Peña  

# Bachelor of Science in Computer Science  

# Southern New Hampshire University

# 

# GitHub: https://github.com/anniecrosariopena

# 

# Professional ePortfolio: https://anniecrosariopena.github.io/



