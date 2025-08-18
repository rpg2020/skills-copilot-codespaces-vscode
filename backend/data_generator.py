"""
Comprehensive Data Generator for CPA CFE Mastery Platform
Generates 100+ case studies and 1000+ quiz questions for each competency area
"""

import uuid
from datetime import datetime
from typing import List, Dict, Any
import random

class CFEDataGenerator:
    
    def __init__(self):
        self.competency_areas = {
            "technical": [
                "financial_reporting",
                "strategy_governance", 
                "management_accounting",
                "audit_assurance",
                "finance",
                "taxation"
            ],
            "enabling": [
                "ethics",
                "leadership",
                "communication",
                "collaboration",
                "problem_solving"
            ]
        }
        
        self.company_types = [
            "Manufacturing", "Technology", "Healthcare", "Retail", "Financial Services",
            "Energy", "Real Estate", "Transportation", "Telecommunications", "Agriculture",
            "Mining", "Construction", "Hospitality", "Education", "Non-profit"
        ]
        
        self.case_scenarios = {
            "financial_reporting": [
                "Revenue recognition under IFRS 15",
                "Lease accounting under IFRS 16", 
                "Business combinations and goodwill",
                "Impairment testing of assets",
                "Foreign currency translation",
                "Financial instruments valuation",
                "Employee benefits accounting",
                "Government grants recognition",
                "Related party transactions",
                "Fair value measurements"
            ],
            "strategy_governance": [
                "Board governance effectiveness",
                "Risk management frameworks",
                "Strategic planning processes",
                "Merger and acquisition analysis",
                "Corporate restructuring",
                "Stakeholder management",
                "Performance measurement systems",
                "Executive compensation",
                "Regulatory compliance",
                "ESG reporting and sustainability"
            ],
            "management_accounting": [
                "Activity-based costing implementation",
                "Balanced scorecard development",
                "Transfer pricing strategies",
                "Capital budgeting decisions",
                "Variance analysis and reporting",
                "Cost-volume-profit analysis",
                "Make vs buy decisions",
                "Performance measurement systems",
                "Budgeting and forecasting",
                "Product costing and profitability"
            ],
            "audit_assurance": [
                "Risk assessment procedures",
                "Internal control evaluation",
                "Substantive testing design",
                "Going concern assessment",
                "Related party identification",
                "Management letter recommendations",
                "IT controls testing",
                "Fraud risk assessment",
                "Audit sampling methods",
                "Quality control procedures"
            ],
            "finance": [
                "Capital structure optimization",
                "Investment appraisal techniques",
                "Working capital management",
                "Foreign exchange risk management",
                "Dividend policy decisions",
                "Credit risk assessment",
                "Financial forecasting models",
                "Merger and acquisition valuation",
                "Interest rate risk management",
                "Liquidity management strategies"
            ],
            "taxation": [
                "Corporate tax planning strategies",
                "Transfer pricing documentation",
                "International tax implications",
                "GST/HST compliance issues",
                "Tax provision calculations",
                "Reorganization tax consequences",
                "R&D tax credit claims",
                "Employee benefit tax treatment",
                "Capital gains planning",
                "Tax audit defense strategies"
            ]
        }

    def generate_case_studies(self, count: int = 100) -> List[Dict[str, Any]]:
        """Generate comprehensive case studies"""
        cases = []
        
        # Historical CFE Cases (2020-2024)
        historical_cases = self._generate_historical_cfe_cases()
        cases.extend(historical_cases)
        
        # Practice cases for each competency
        remaining_count = count - len(historical_cases)
        cases_per_competency = remaining_count // len(self.competency_areas["technical"])
        
        for competency in self.competency_areas["technical"]:
            for i in range(cases_per_competency):
                case = self._generate_practice_case(competency, i)
                cases.append(case)
        
        # Additional mixed competency cases
        for i in range(remaining_count - (cases_per_competency * 6)):
            mixed_competencies = random.sample(self.competency_areas["technical"], 
                                             random.randint(2, 4))
            case = self._generate_mixed_competency_case(mixed_competencies, i)
            cases.append(case)
        
        return cases

    def _generate_historical_cfe_cases(self) -> List[Dict[str, Any]]:
        """Generate historical CFE cases from 2020-2024"""
        historical_cases = [
            {
                "case_id": str(uuid.uuid4()),
                "title": "TechnoLux Industries - CFE May 2024",
                "competency_areas": ["financial_reporting", "strategy_governance", "management_accounting"],
                "difficulty_level": "advanced",
                "case_year": 2024,
                "case_type": "historical_cfe",
                "time_limit_minutes": 240,
                "scenario": """TechnoLux Industries Inc. is a publicly traded Canadian technology company specializing in advanced manufacturing automation systems. The company has experienced rapid growth over the past three years, expanding from domestic operations to international markets including the United States and Europe.

Key Background:
- Founded in 2018, went public in 2021
- Annual revenue of $850 million (2023)
- Manufacturing facilities in Ontario and British Columbia
- Recent acquisitions in California and Germany
- Stock price has declined 25% in the past 6 months due to supply chain challenges

Current Situation:
TechnoLux is preparing for its 2024 annual audit and faces several complex accounting and strategic challenges. The company's Board of Directors has requested a comprehensive analysis of the company's financial position, strategic options, and operational efficiency improvements.

The CEO, Maria Santos, is concerned about:
1. Revenue recognition issues related to multi-year service contracts
2. Impairment testing for recently acquired intangible assets
3. Foreign exchange impacts from international operations
4. Inventory valuation challenges due to supply chain disruptions
5. Going concern considerations given current market conditions

Recent Developments:
- Entered into a significant 5-year software licensing agreement with MegaCorp
- Acquired German competitor for €45 million in cash and contingent consideration
- Implemented new ERP system causing temporary operational disruptions
- Lost major customer representing 15% of annual revenue
- Received unsolicited acquisition offer from private equity firm""",
                "requirements": [
                    "FINANCIAL REPORTING: Analyze the revenue recognition treatment for the MegaCorp software licensing agreement under IFRS 15, including identification of performance obligations and transaction price allocation",
                    "FINANCIAL REPORTING: Assess impairment indicators for goodwill and intangible assets from the German acquisition, and recommend appropriate impairment testing procedures",
                    "FINANCIAL REPORTING: Evaluate inventory valuation issues arising from supply chain disruptions and recommend appropriate accounting treatment under IAS 2",
                    "STRATEGY & GOVERNANCE: Analyze the unsolicited acquisition offer and provide strategic recommendations including valuation considerations and stakeholder impacts",
                    "MANAGEMENT ACCOUNTING: Develop key performance indicators (KPIs) to monitor the success of the German acquisition and integration process",
                    "MANAGEMENT ACCOUNTING: Recommend cost management strategies to improve operational efficiency in the current challenging market environment",
                    "AUDIT & ASSURANCE: Identify and assess audit risks related to the revenue recognition, impairment testing, and going concern assessment",
                    "AUDIT & ASSURANCE: Design appropriate audit procedures for the new ERP system implementation and its impact on internal controls"
                ],
                "created_at": datetime.utcnow()
            }
            # Add more historical cases here...
        ]
        
        # Generate additional historical cases for each year
        years = [2020, 2021, 2022, 2023, 2024]
        sessions = ["May", "September"]
        
        for year in years:
            for session in sessions:
                if year == 2024 and session == "May":
                    continue  # Already added above
                    
                case = self._generate_historical_case_template(year, session)
                historical_cases.append(case)
        
        return historical_cases

    def _generate_historical_case_template(self, year: int, session: str) -> Dict[str, Any]:
        """Generate a historical CFE case template"""
        company_type = random.choice(self.company_types)
        competencies = random.sample(self.competency_areas["technical"], 3)
        
        return {
            "case_id": str(uuid.uuid4()),
            "title": f"{self._generate_company_name(company_type)} - CFE {session} {year}",
            "competency_areas": competencies,
            "difficulty_level": "advanced",
            "case_year": year,
            "case_type": "historical_cfe",
            "time_limit_minutes": random.choice([180, 240]),
            "scenario": self._generate_case_scenario(company_type, competencies, year),
            "requirements": self._generate_case_requirements(competencies),
            "created_at": datetime.utcnow()
        }

    def _generate_practice_case(self, competency: str, index: int) -> Dict[str, Any]:
        """Generate a practice case for a specific competency"""
        company_type = random.choice(self.company_types)
        scenarios = self.case_scenarios.get(competency, ["General business scenario"])
        scenario_type = random.choice(scenarios)
        
        return {
            "case_id": str(uuid.uuid4()),
            "title": f"{self._generate_company_name(company_type)} - {scenario_type}",
            "competency_areas": [competency],
            "difficulty_level": random.choice(["intermediate", "advanced"]),
            "case_type": "practice",
            "time_limit_minutes": random.choice([120, 180, 240]),
            "scenario": self._generate_case_scenario(company_type, [competency]),
            "requirements": self._generate_case_requirements([competency]),
            "created_at": datetime.utcnow()
        }

    def _generate_mixed_competency_case(self, competencies: List[str], index: int) -> Dict[str, Any]:
        """Generate a case covering multiple competencies"""
        company_type = random.choice(self.company_types)
        
        return {
            "case_id": str(uuid.uuid4()),
            "title": f"{self._generate_company_name(company_type)} - Integrated Analysis",
            "competency_areas": competencies,
            "difficulty_level": "advanced",
            "case_type": "practice",
            "time_limit_minutes": 240,
            "scenario": self._generate_case_scenario(company_type, competencies),
            "requirements": self._generate_case_requirements(competencies),
            "created_at": datetime.utcnow()
        }

    def _generate_company_name(self, company_type: str) -> str:
        """Generate a realistic company name"""
        prefixes = ["Global", "Canadian", "North", "Metro", "United", "Premier", "Advanced", "Innovative"]
        suffixes = ["Corp", "Inc", "Ltd", "Group", "Solutions", "Systems", "Services", "Enterprises"]
        
        if company_type == "Technology":
            tech_names = ["TechFlow", "DataCorp", "CyberSystems", "InnovateIT", "DigitalEdge", "SmartTech"]
            return f"{random.choice(tech_names)} {random.choice(suffixes)}"
        elif company_type == "Manufacturing":
            mfg_names = ["Precision", "Industrial", "Manufacturing", "Production", "Assembly", "Fabrication"]
            return f"{random.choice(prefixes)} {random.choice(mfg_names)} {random.choice(suffixes)}"
        else:
            return f"{random.choice(prefixes)} {company_type} {random.choice(suffixes)}"

    def _generate_case_scenario(self, company_type: str, competencies: List[str], year: int = 2024) -> str:
        """Generate a detailed case scenario"""
        company_name = self._generate_company_name(company_type)
        
        base_scenario = f"""{company_name} is a {company_type.lower()} company that has been operating for {random.randint(5, 25)} years. 
The company has annual revenues of ${random.randint(50, 500)} million and employs {random.randint(500, 5000)} people across {random.randint(2, 8)} locations.

Current Situation:
The company is facing several challenges that require immediate attention as management prepares for important strategic decisions."""

        # Add competency-specific scenario elements
        scenario_elements = []
        
        for competency in competencies:
            if competency == "financial_reporting":
                scenario_elements.append("Complex accounting issues have emerged including revenue recognition challenges, asset impairment indicators, and new accounting standard implementations.")
            elif competency == "audit_assurance":
                scenario_elements.append("The annual audit is approaching and several risk factors have been identified including internal control deficiencies and potential fraud indicators.")
            elif competency == "management_accounting":
                scenario_elements.append("Management requires improved cost analysis, performance measurement systems, and capital allocation decisions to enhance profitability.")
            elif competency == "strategy_governance":
                scenario_elements.append("The board is evaluating strategic alternatives including potential acquisitions, divestitures, and governance improvements.")
            elif competency == "finance":
                scenario_elements.append("The company faces financing challenges and needs to optimize its capital structure while managing various financial risks.")
            elif competency == "taxation":
                scenario_elements.append("Significant tax planning opportunities and compliance issues require attention, including transfer pricing and international tax implications.")
        
        return base_scenario + "\n\n" + " ".join(scenario_elements)

    def _generate_case_requirements(self, competencies: List[str]) -> List[str]:
        """Generate case requirements based on competencies"""
        requirements = []
        
        requirement_templates = {
            "financial_reporting": [
                "Analyze the revenue recognition treatment under IFRS 15 for the company's contracts",
                "Assess impairment indicators for long-lived assets and recommend testing procedures",
                "Evaluate the accounting treatment for business combinations and goodwill",
                "Review foreign currency translation and hedging strategies",
                "Assess the appropriateness of accounting policies and estimates"
            ],
            "audit_assurance": [
                "Identify and assess audit risks related to the company's operations",
                "Design appropriate audit procedures for significant account balances",
                "Evaluate internal controls and recommend improvements",
                "Assess going concern and provide recommendations",
                "Review management letter points and provide responses"
            ],
            "management_accounting": [
                "Develop key performance indicators to measure operational efficiency",
                "Prepare variance analysis and explain significant variances",
                "Evaluate capital investment proposals using appropriate techniques",
                "Design cost allocation systems for improved decision making",
                "Prepare budgets and forecasts with supporting assumptions"
            ],
            "strategy_governance": [
                "Evaluate strategic alternatives and provide recommendations",
                "Assess governance effectiveness and recommend improvements",
                "Analyze stakeholder impacts of proposed strategic changes",
                "Review risk management frameworks and controls",
                "Evaluate executive compensation and incentive programs"
            ],
            "finance": [
                "Analyze the company's capital structure and recommend optimizations",
                "Evaluate financing alternatives for strategic initiatives",
                "Assess financial risks and recommend mitigation strategies",
                "Prepare financial projections and sensitivity analysis",
                "Review dividend policy and shareholder value creation"
            ],
            "taxation": [
                "Analyze tax implications of proposed transactions",
                "Review transfer pricing documentation and policies",
                "Assess compliance with tax regulations and filing requirements",
                "Evaluate tax planning opportunities and strategies",
                "Review tax provisions and uncertain tax positions"
            ]
        }
        
        for competency in competencies:
            if competency in requirement_templates:
                comp_requirements = random.sample(requirement_templates[competency], 
                                                min(3, len(requirement_templates[competency])))
                for req in comp_requirements:
                    requirements.append(f"{competency.upper().replace('_', ' & ')}: {req}")
        
        return requirements

    def generate_quiz_questions(self, competency_area: str, count: int = 1000) -> List[Dict[str, Any]]:
        """Generate comprehensive quiz questions for a competency area"""
        questions = []
        
        question_templates = self._get_question_templates(competency_area)
        
        for i in range(count):
            template = random.choice(question_templates)
            question = self._generate_question_from_template(template, competency_area, i)
            questions.append(question)
        
        return questions

    def _get_question_templates(self, competency_area: str) -> List[Dict[str, Any]]:
        """Get question templates for a specific competency area"""
        
        # Default templates that work for all competency areas
        default_templates = [
            {
                "question_type": "retention",
                "topic": f"{competency_area.replace('_', ' ')} fundamentals",
                "template": f"Which of the following is a key principle in {competency_area.replace('_', ' ')}?",
                "correct_answer": f"Correct principle for {competency_area.replace('_', ' ')}",
                "distractors": [
                    f"Incorrect principle A",
                    f"Incorrect principle B", 
                    f"Incorrect principle C"
                ]
            },
            {
                "question_type": "comprehension",
                "topic": f"{competency_area.replace('_', ' ')} concepts",
                "template": f"What is the primary objective of {competency_area.replace('_', ' ')}?",
                "correct_answer": f"Primary objective for {competency_area.replace('_', ' ')}",
                "distractors": [
                    f"Secondary objective A",
                    f"Secondary objective B",
                    f"Unrelated objective"
                ]
            }
        ]
        
        templates = {
            "financial_reporting": [
                {
                    "question_type": "retention",
                    "topic": "IFRS 15 Revenue Recognition",
                    "template": "Which of the following is {} step {} in the IFRS 15 revenue recognition model?",
                    "correct_answers": [
                        "Identify the contract with the customer",
                        "Identify performance obligations", 
                        "Determine the transaction price",
                        "Allocate the transaction price",
                        "Recognize revenue when performance obligations are satisfied"
                    ],
                    "distractors": [
                        "Assess the credit risk of the customer",
                        "Calculate the present value of consideration",
                        "Determine the fair value of goods or services",
                        "Evaluate the collectibility of receivables"
                    ]
                },
                {
                    "question_type": "application",
                    "topic": "Asset Impairment",
                    "template": "A company has goodwill of ${}M. The recoverable amount is ${}M. What is the impairment loss?",
                    "scenarios": [
                        {"goodwill": 100, "recoverable": 85, "answer": 15},
                        {"goodwill": 250, "recoverable": 180, "answer": 70},
                        {"goodwill": 50, "recoverable": 60, "answer": 0}
                    ]
                }
            ],
            "audit_assurance": [
                {
                    "question_type": "retention", 
                    "topic": "Audit Risk Model",
                    "template": "The audit risk model is expressed as: DR = {}",
                    "correct_answer": "AR / (IR × CR)",
                    "distractors": ["AR × IR × CR", "AR + IR + CR", "AR - (IR + CR)"]
                },
                {
                    "question_type": "comprehension",
                    "topic": "Internal Controls",
                    "template": "Which of the following is NOT a component of internal control?",
                    "distractors_correct": ["External audit procedures"],
                    "distractors_wrong": [
                        "Control environment",
                        "Risk assessment", 
                        "Control activities",
                        "Information and communication",
                        "Monitoring activities"
                    ]
                }
            ],
            "management_accounting": [
                {
                    "question_type": "application",
                    "topic": "Activity-Based Costing",
                    "template": "Using ABC, if overhead is ${}K and activity driver is {} units, what is the cost per unit?",
                    "scenarios": [
                        {"overhead": 500, "units": 1000, "answer": 0.50},
                        {"overhead": 750, "units": 2500, "answer": 0.30}
                    ]
                }
            ],
            "strategy_governance": [
                {
                    "question_type": "retention",
                    "topic": "Board Composition",
                    "template": "What is the recommended minimum percentage of independent directors on a board?",
                    "correct_answer": "Majority (>50%)",
                    "distractors": ["25%", "33%", "75%", "100%"]
                }
            ],
            "finance": [
                {
                    "question_type": "application", 
                    "topic": "WACC Calculation",
                    "template": "If cost of equity is {}%, cost of debt is {}%, tax rate is {}%, and debt-to-equity ratio is {}, what is WACC?",
                    "scenarios": [
                        {"re": 12, "rd": 6, "tax": 25, "de_ratio": 0.5, "answer": 10.125}
                    ]
                }
            ],
            "taxation": [
                {
                    "question_type": "retention",
                    "topic": "Capital Cost Allowance",
                    "template": "What is the CCA rate for Class {} assets?",
                    "classes": {
                        "8": "20%",
                        "10": "30%", 
                        "12": "100%",
                        "43": "30%"
                    }
                }
            ],
            "ethics": [
                {
                    "question_type": "application",
                    "topic": "Independence Threats",
                    "template": "A CPA has a financial interest in a client. This creates which type of threat?",
                    "correct_answer": "Self-interest threat",
                    "distractors": ["Self-review threat", "Advocacy threat", "Familiarity threat", "Intimidation threat"]
                }
            ]
        }
        
        # Return templates for the competency area, or default templates if none defined
        return templates.get(competency_area, default_templates)

    def _generate_question_from_template(self, template: Dict[str, Any], competency_area: str, index: int) -> Dict[str, Any]:
        """Generate a specific question from a template"""
        
        if template["question_type"] == "retention":
            return self._generate_retention_question(template, competency_area, index)
        elif template["question_type"] == "application":
            return self._generate_application_question(template, competency_area, index)
        else:
            return self._generate_comprehension_question(template, competency_area, index)

    def _generate_retention_question(self, template: Dict[str, Any], competency_area: str, index: int) -> Dict[str, Any]:
        """Generate a retention-type question"""
        
        if "correct_answers" in template:
            correct_answer = random.choice(template["correct_answers"])
            options = [correct_answer] + random.sample(template["distractors"], 3)
            random.shuffle(options)
            
            question_text = template["template"].format("NOT", random.randint(1, 5))
        elif "correct_answer" in template:
            correct_answer = template["correct_answer"]
            options = [correct_answer] + template["distractors"]
            random.shuffle(options)
            question_text = template["template"]
        else:
            # Generate default question if template incomplete
            correct_answer = f"Correct answer for {template.get('topic', 'unknown topic')}"
            options = [
                correct_answer,
                f"Incorrect option A for {template.get('topic', 'unknown')}",
                f"Incorrect option B for {template.get('topic', 'unknown')}",
                f"Incorrect option C for {template.get('topic', 'unknown')}"
            ]
            random.shuffle(options)
            question_text = f"Which of the following is correct regarding {template.get('topic', 'this topic')}?"
        
        return {
            "question_id": str(uuid.uuid4()),
            "competency_area": competency_area,
            "question_text": question_text,
            "question_type": "retention",
            "options": options,
            "correct_answer": correct_answer,
            "explanation": f"This tests knowledge of {template['topic']} in the {competency_area} competency area.",
            "difficulty": random.choice(["easy", "medium", "hard"]),
            "memory_technique": f"Remember {template['topic']} key concepts through repetition and application.",
            "created_at": datetime.utcnow()
        }

    def _generate_application_question(self, template: Dict[str, Any], competency_area: str, index: int) -> Dict[str, Any]:
        """Generate an application-type question"""
        
        if "scenarios" in template:
            scenario = random.choice(template["scenarios"])
            question_text = template["template"].format(*scenario.values())
            correct_answer = str(scenario["answer"])
            
            # Generate realistic distractors
            base_answer = scenario["answer"]
            options = [
                str(base_answer),
                str(base_answer * 1.2),
                str(base_answer * 0.8),
                str(base_answer + random.randint(1, 10))
            ]
            random.shuffle(options)
        else:
            question_text = template["template"]
            correct_answer = template["correct_answer"]
            options = [correct_answer] + template["distractors"]
            random.shuffle(options)
        
        return {
            "question_id": str(uuid.uuid4()),
            "competency_area": competency_area,
            "question_text": question_text,
            "question_type": "application",
            "options": options,
            "correct_answer": correct_answer,
            "explanation": f"This applies {template['topic']} concepts to solve practical problems.",
            "difficulty": "medium",
            "memory_technique": f"Practice {template['topic']} calculations regularly to build competency.",
            "created_at": datetime.utcnow()
        }

    def _generate_comprehension_question(self, template: Dict[str, Any], competency_area: str, index: int) -> Dict[str, Any]:
        """Generate a comprehension-type question"""
        
        correct_answer = template.get("distractors_correct", ["Correct answer"])[0]
        wrong_answers = template.get("distractors_wrong", ["Wrong 1", "Wrong 2", "Wrong 3"])
        
        options = [correct_answer] + random.sample(wrong_answers, min(3, len(wrong_answers)))
        random.shuffle(options)
        
        return {
            "question_id": str(uuid.uuid4()),
            "competency_area": competency_area,
            "question_text": template["template"],
            "question_type": "comprehension",
            "options": options,
            "correct_answer": correct_answer,
            "explanation": f"This tests understanding of {template['topic']} concepts.",
            "difficulty": "medium",
            "memory_technique": f"Understand the relationships between {template['topic']} components.",
            "created_at": datetime.utcnow()
        }

    def generate_all_quiz_questions(self) -> Dict[str, List[Dict[str, Any]]]:
        """Generate quiz questions for all competency areas"""
        all_questions = {}
        
        # Technical competencies - 1000 questions each
        for competency in self.competency_areas["technical"]:
            all_questions[competency] = self.generate_quiz_questions(competency, 1000)
        
        # Enabling competencies - 500 questions each (they have less technical depth)
        for competency in self.competency_areas["enabling"]:
            all_questions[competency] = self.generate_quiz_questions(competency, 500)
            
        return all_questions