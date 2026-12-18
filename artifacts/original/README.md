# CS340AnnieRosarioPenaRepository

From Data to Rescue: Building the Grazioso Salvare Dashboard

This repository contains my Project Two work for CS-340 Client/Server Development. The project involved developing a client/server application for Grazioso Salvare using MongoDB, Python and Dash. The application connects an animal shelter database to an interactive dashboard that lets users filter animal records based on search-and-rescue criteria and visualize the resulting data.

How do you write programs that are maintainable, readable, and adaptable?

I write maintainable, readable and adaptable programs by separating functionality into reusable components, using meaningful names, organizing code logically and documenting important sections of the program. This was very important while developing the CRUD Python module in Project One. Instead of placing all of the MongoDB operations directly inside the dashboard I created an AnimalShelter class that handled the create, read, update and delete operations separately.

This approach became absolutely useful in Project Two because I was able to reuse the CRUD module to connect the dashboard to MongoDB instead of rewriting the database connection and operations. Separating the database functionality from the dashboard also made the application easier to understand and modify. In the future the CRUD module could be reused or adapted for other Python applications that need to interact with the same MongoDB database including different dashboards or administrative applications.

How do you approach a problem as a computer scientist?

I approach problems by first identifying the requirements and then breaking the larger problem into smaller components that can be developed and tested individually. For the Grazioso Salvare project, I first needed to understand what information the client needed from the animal shelter database. I then translated the rescue-animal requirements into MongoDB queries before connecting those queries to the dashboard's interactive components.

My approach to this project was different from many previous programming assignments because I was not developing one isolated program. I had to consider how multiple components worked together including MongoDB, the CRUD Python module, the data table, user-selected filters, charts and the geolocation map. Testing each component individually before combining them helped me identify problems more easily. In future database projects I would continue to begin with the client's requirements, analyze the structure of the available data, design appropriate queries, separate database functionality from the user interface and test each component throughout development.

What do computer scientists do, and why does it matter?

Computer scientists use technology and computational problem-solving to transform requirements and data into useful solutions. Their work is not only about writing code, it also involves understanding problems, designing systems, organizing and analyzing information, testing solutions and creating applications that people can use effectively.

This project shows how that work can directly support an organization like Grazioso Salvare. Instead of manually searching through thousands of animal records the dashboard lets users filter the database according to specific rescue-training requirements. The interactive table, breed visualization and geolocation map make the information easier to understand and help users identify possible search-and-rescue candidates more efficiently. A system like this can reduce the time required to analyze data and allow an organization to focus more of its effort on its actual mission.
