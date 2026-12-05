# AIOps
  AIOps is the process of applying AI to automate and improve IT operations
 

# CODE NAVIGATION:

		# FOR INFRASTRACTURE:
		Navigate to terraform / main.tf to review resources created including:
		-iam
		-network
		-ecr
		-rds
		-eks
		-dns


		# APPLICATION:
		Navigate to application/ flask-app to review  application created:
		-app.py
		-int_db.py
		-rag_agent.py
		-streamlit_app.py


        # DOCKERLIZING THE APPLICATION:
        -Dockerfile: for dockerlizing(app image creation) the application 


		# K8S MANIFESTS:
		Navigate to kube-app-postgres/ to review  the K8S manifests including:
		-deployment
		-config
		-secret


		# CICD PIPELINE : 
		-go to .github/workflow/pipeline.yml : to understand the pipeline stages,jobs, actions and tasks


		# ENVIRONMENT PACKAGES: 
		-go to pyproject.toml to understand what packages being installed (for local run or cloud)



# CODE RUN:
		# LOCAL RUN:
				SET APPLICATION ENV
				#=======================
				conda create -n flaskenv
				conda env install pip
				pip install flask psycopg2-binary



				SET APPLICATION DB
				#=======================
				sudo docker pull postgres
				docker run -i -p 5432:5432 --name mypostgres -e POSTGRES_PASSWORD=postgres -d postgres
				docker exec -it mypostgres bin/bash
				psql postgres postgres
				create a db called flask_db (postgres=# CREATE DATABASE flask_db;)

				If needed:
				CREATING A NEW USER
				postgres# CREATE USER cesar WITH PASSWORD '12345';
				postgres# GRANT ALL PRIVILEGES ON DATABASE flask_db TO cesar;

				OTHER COMMANDS
				postgres# \l               # list db 
				postgres# \c flask_db      # switch to flask_db
				postgres# \d               # check available tables
				postgres# select * from <tablename>
				postgres# \q               # quit

				export POSTGRES_DB="flask_db"
				export POSTGRES_USER="cesar"
				export POSTGRES_PASSWORD="12345"
				export POSTGRES_URL="localhost" or.....a given url


				\c flask_db
				CREATE TABLE books (
					id SERIAL PRIMARY KEY,
					title VARCHAR(100) NOT NULL,
					author VARCHAR(100) NOT NULL,
					pages_num INT NOT NULL,
					review TEXT
				);

				\d : list tables
				flask_db=# ALTER TABLE books OWNER TO cesar;


				RUN THE APPLICATION
				#=======================
				go to Flask-app/ : app-flask/
					python3 init_db.py : to initiate the  DB
					python3 app.py or python3 -m flask run : to run the application (and get a local url to for testing)




		# CLOUD RUN:
			# Interacting with the deployed cluster
			1. Install Required CLI Tools (If Not Already Installed)
				• AWS CLI v2
				• kubectl: Used to inspect nodes, deploy containers, and check logs inside Kubernetes.
						(sudo snap install kubectl --classic)
			2. Configure Your test-user Credentials Locally
				aws configure
					• AWS Access Key ID: <your-test-user-access-key>
					• AWS Secret Access Key: <your-test-user-secret-key>
					• Default region name: us-east-2
					• Default output format: json
			3. Verify your terminal is authenticated as test-user:bash
					• aws sts get-caller-identity


			4. Connect kubectl to Your EKS Cluster
				aws eks update-kubeconfig --region us-east-2 --name test-aiops-use2-eks


			5. Run Your First kubectl Commands
				kubectl cluster-info
				kubectl get namespaces
				kubectl get nodes
				kubectl get pods -A

			6. Deploy and Manage Applications
				Once kubectl get nodes shows your EC2 nodes as Ready, you interact with the cluster by applying declarative YAML files:

				# Deploy an application (Deployment, Service, Secrets, etc.)
					kubectl apply -f deployment.yaml

			7. Check running pods and public LoadBalancer URLs
				kubectl get pods
				kubectl get services

			8. View live container logs or open a shell inside a pod
				kubectl logs <pod-name>
				kubectl exec -it <pod-name> -- /bin/sh

			9. View you application
				kubectl get svc OR kubectl get svc flask-app-service (glab the <EXTERNAL-IP> )
				Open http://<EXTERNAL-IP> in your browser.

		# CUSTOM DOMAIN:
		    TO access the apps from custom domain: 
			  - Uncomment the dns terrafom code from terraform/main.tf (1)
			  - Provide the loadbalancer urls from "kubectl get svc" into terraform/main.tf  (2) 
			  - Use manifests from kube-app-postgres/custom-domain-manifests : review them for update before apply




CLEAN UP: before terraform deploy - manually delete:
- the loadbalancers auto-created during k8s deployment
- images on ecr
- VPC 




#=======================================================================================K8S RUN
# Change: host='localhost'                 host='postgres-service'




# REFERENCE
# https://www.digitalocean.com/community/tutorials/how-to-use-a-postgresql-database-in-a-flask-application -->