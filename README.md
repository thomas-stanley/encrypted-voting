TODO:

* ~~link voter token to the specific voting session~~
* ~~fix the infinite loop in the schedule for the end routine~~
* ~~give users their receipt after voting~~ and setup the merkle proof
* ~~link decryption shares in the db so they can be published - publish them all with the results~~
* ~~add css for styling~~

High Priority:
* Ensure merkle tree lookup is working
* add email support for sending voting token
* add js for styling and improving some features (such as easier merkle tree lookup)
* host the website (potentially with https)

Medium Priorty:
* fix startup.sh file so it works properly on bash

Low Priority:
* write unit tests
* add a verification when you cast a vote to ensure that it is your choice (a small popup)
* add ajax for real-time updates (such as amount of time remaining for vote)


For setup on systems that support bash, run:
`source ./startup.sh`