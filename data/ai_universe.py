# Every major AI/ML subfield for broad search coverage
AI_SUBFIELDS = [
    "machine learning", "deep learning", "neural networks", "statistical learning",
    "probabilistic models", "Bayesian inference", "optimization",
    "natural language processing", "large language models", "transformers",
    "text generation", "information retrieval", "question answering",
    "machine translation", "sentiment analysis", "dialogue systems",
    "computer vision", "image recognition", "object detection",
    "image segmentation", "video understanding", "3D vision",
    "generative image models", "diffusion models", "visual representation learning",
    "graph neural networks", "graph representation learning", "knowledge graphs",
    "relational learning", "geometric deep learning",
    "reinforcement learning", "multi-agent systems", "agentic AI",
    "autonomous agents", "decision making", "planning", "robotics", "sim-to-real",
    "generative AI", "multimodal learning", "vision language models",
    "speech recognition", "audio generation",
    "AI for healthcare", "medical imaging", "computational biology",
    "bioinformatics", "drug discovery", "AI for science", "neurological data analysis",
    "efficient deep learning", "model compression", "federated learning",
    "distributed ML", "neural architecture search",
    "AI safety", "AI alignment", "interpretability", "explainable AI",
    "fairness in ML", "robustness", "adversarial machine learning",
    "causal inference", "theoretical machine learning",
    "self-supervised learning", "contrastive learning", "few-shot learning",
    "meta-learning", "transfer learning", "continual learning",
    "anomaly detection", "time series", "recommendation systems",
]

# Verified faculty directory URLs for top AI research universities
AI_RESEARCH_UNIVERSITIES = [
    {
        "name": "MIT",
        "departments": ["Computer Science", "EECS", "Brain and Cognitive Sciences"],
        "faculty_urls": [
            "https://www.csail.mit.edu/people",
            "https://www.eecs.mit.edu/people/faculty-advisors/",
        ]
    },
    {
        "name": "Stanford University",
        "departments": ["Computer Science", "Statistics", "Electrical Engineering"],
        "faculty_urls": [
            "https://www.cs.stanford.edu/people/faculty",
        ]
    },
    {
        "name": "Carnegie Mellon University",
        "departments": ["Computer Science", "Machine Learning", "Robotics"],
        "faculty_urls": [
            "https://www.scs.cmu.edu/directory/",
            "https://csd.cmu.edu/people/faculty",
            "https://www.cs.cmu.edu/research/faculty",
        ]
    },
    {
        "name": "UC Berkeley",
        "departments": ["Computer Science", "EECS", "Statistics"],
        "faculty_urls": [
            "https://eecs.berkeley.edu/people/faculty/",
            "https://www2.eecs.berkeley.edu/Faculty/Lists/faculty.html",
        ]
    },
    {
        "name": "University of Washington",
        "departments": ["Computer Science", "Statistics"],
        "faculty_urls": [
            "https://www.cs.washington.edu/people/faculty",
        ]
    },
    {
        "name": "Princeton University",
        "departments": ["Computer Science", "Electrical Engineering"],
        "faculty_urls": [
            "https://www.cs.princeton.edu/people/faculty",
        ]
    },
    {
        "name": "Cornell University",
        "departments": ["Computer Science", "Information Science"],
        "faculty_urls": [
            "https://www.cs.cornell.edu/people/faculty",
        ]
    },
    {
        "name": "University of Michigan",
        "departments": ["Computer Science", "EECS"],
        "faculty_urls": [
            "https://cse.engin.umich.edu/people/faculty/",
        ]
    },
    {
        "name": "Georgia Tech",
        "departments": ["Computer Science", "Interactive Computing"],
        "faculty_urls": [
            "https://scs.gatech.edu/people/faculty",
            "https://ic.gatech.edu/people/faculty",
        ]
    },
    {
        "name": "University of Illinois Urbana-Champaign",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://siebelschool.illinois.edu/about/people/all-faculty",
        ]
    },
    {
        "name": "Columbia University",
        "departments": ["Computer Science", "Data Science"],
        "faculty_urls": [
            "https://www.cs.columbia.edu/people/faculty/",
        ]
    },
    {
        "name": "New York University",
        "departments": ["Computer Science", "Data Science", "Courant Institute"],
        "faculty_urls": [
            "https://cs.nyu.edu/dynamic/people/faculty/",
        ]
    },
    {
        "name": "Harvard University",
        "departments": ["Computer Science", "Applied Mathematics"],
        "faculty_urls": [
            "https://seas.harvard.edu/computer-science/faculty-research",
        ]
    },
    {
        "name": "University of Texas Austin",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://www.cs.utexas.edu/people",
        ]
    },
    {
        "name": "University of California San Diego",
        "departments": ["Computer Science", "Cognitive Science"],
        "faculty_urls": [
            "https://cse.ucsd.edu/faculty",
        ]
    },
    {
        "name": "University of California Los Angeles",
        "departments": ["Computer Science", "Statistics"],
        "faculty_urls": [
            "https://www.cs.ucla.edu/faculty-research/faculty/",
        ]
    },
    {
        "name": "Johns Hopkins University",
        "departments": ["Computer Science", "Biomedical Engineering"],
        "faculty_urls": [
            "https://www.cs.jhu.edu/faculty/",
        ]
    },
    {
        "name": "University of Pennsylvania",
        "departments": ["Computer Science", "CIS"],
        "faculty_urls": [
            "https://www.cis.upenn.edu/about-cis/people/standing-faculty/",
        ]
    },
    {
        "name": "Yale University",
        "departments": ["Computer Science", "Statistics and Data Science"],
        "faculty_urls": [
            "https://cpsc.yale.edu/people/faculty",
        ]
    },
    {
        "name": "University of Maryland",
        "departments": ["Computer Science", "UMIACS"],
        "faculty_urls": [
            "https://www.cs.umd.edu/people/faculty",
        ]
    },
    {
        "name": "University of Massachusetts Amherst",
        "departments": ["Computer Science"],
        "faculty_urls": [
            "https://www.cics.umass.edu/faculty",
        ]
    },
    {
        "name": "University of Southern California",
        "departments": ["Computer Science", "Information Sciences Institute"],
        "faculty_urls": [
            "https://www.cs.usc.edu/about/faculty/",
        ]
    },
    {
        "name": "Purdue University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://www.cs.purdue.edu/people/faculty/index.html",
        ]
    },
    {
        "name": "University of Wisconsin Madison",
        "departments": ["Computer Science", "Statistics"],
        "faculty_urls": [
            "https://www.cs.wisc.edu/about/people/faculty/",
        ]
    },
    {
        "name": "Duke University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://cs.duke.edu/people/faculty",
        ]
    },
    {
        "name": "Boston University",
        "departments": ["Computer Science", "Electrical Engineering"],
        "faculty_urls": [
            "https://www.bu.edu/cs/people/faculty/",
        ]
    },
    {
        "name": "Northeastern University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://www.khoury.northeastern.edu/people/faculty/",
        ]
    },
    {
        "name": "Ohio State University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://cse.osu.edu/people/faculty",
        ]
    },
    {
        "name": "Penn State University",
        "departments": ["Computer Science", "IST"],
        "faculty_urls": [
            "https://www.eecs.psu.edu/departments/cse/CSE-Faculty-Directory.aspx",
        ]
    },
    {
        "name": "University of Minnesota",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://cse.umn.edu/cs/faculty",
        ]
    },
    {
        "name": "University of Florida",
        "departments": ["Computer Science", "CISE"],
        "faculty_urls": [
            "https://www.cise.ufl.edu/research/faculty/",
        ]
    },
    {
        "name": "Rice University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://csweb.rice.edu/people/faculty",
        ]
    },
    {
        "name": "Virginia Tech",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://cs.vt.edu/people/faculty.html",
        ]
    },
    {
        "name": "Stony Brook University",
        "departments": ["Computer Science", "Applied Mathematics"],
        "faculty_urls": [
            "https://www.cs.stonybrook.edu/people/faculty",
        ]
    },
    {
        "name": "Rutgers University",
        "departments": ["Computer Science", "ECE", "Biomedical Informatics"],
        "faculty_urls": [
            "https://www.cs.rutgers.edu/people/faculty",
        ]
    },
    {
        "name": "University of Pittsburgh",
        "departments": ["Computer Science", "Intelligent Systems"],
        "faculty_urls": [
            "https://www.cs.pitt.edu/people/faculty",
        ]
    },
    {
        "name": "University of Colorado Boulder",
        "departments": ["Computer Science", "ECEE"],
        "faculty_urls": [
            "https://www.colorado.edu/cs/people/faculty",
        ]
    },
    {
        "name": "University of Rochester",
        "departments": ["Computer Science", "Brain and Cognitive Sciences"],
        "faculty_urls": [
            "https://www.cs.rochester.edu/people/faculty/index.html",
        ]
    },
    {
        "name": "Drexel University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://drexel.edu/cci/about/directory/faculty/",
        ]
    },
    {
        "name": "University of Virginia",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://engineering.virginia.edu/departments/computer-science/faculty",
        ]
    },
    {
        "name": "North Carolina State University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://www.csc.ncsu.edu/people/faculty.php",
        ]
    },
    {
        "name": "Michigan State University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://www.cse.msu.edu/~cse_info/people/faculty.php",
        ]
    },
    {
        "name": "Indiana University",
        "departments": ["Informatics", "Computer Science", "Statistics"],
        "faculty_urls": [
            "https://luddy.indiana.edu/about/directory/faculty.html",
        ]
    },
    {
        "name": "George Mason University",
        "departments": ["Computer Science", "Information Sciences"],
        "faculty_urls": [
            "https://cs.gmu.edu/about/faculty/",
        ]
    },
    {
        "name": "University of Arizona",
        "departments": ["Computer Science", "Data Science"],
        "faculty_urls": [
            "https://cs.arizona.edu/people/faculty",
        ]
    },
    {
        "name": "Vanderbilt University",
        "departments": ["Computer Science", "Electrical Engineering"],
        "faculty_urls": [
            "https://engineering.vanderbilt.edu/cs/faculty-staff/faculty/",
        ]
    },
    {
        "name": "Wayne State University",
        "departments": ["Computer Science", "ECE"],
        "faculty_urls": [
            "https://engineering.wayne.edu/computer-science/faculty",
        ]
    },
    {
        "name": "Temple University",
        "departments": ["Computer Science", "CIS"],
        "faculty_urls": [
            "https://cis.temple.edu/about/people/faculty/",
        ]
    },
    {
        "name": "University of Toronto",
        "departments": ["Computer Science", "Statistics"],
        "faculty_urls": [
            "https://web.cs.toronto.edu/people/faculty",
        ]
    },
]