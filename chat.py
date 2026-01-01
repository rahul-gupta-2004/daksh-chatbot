import pandas as pd
from dotenv import load_dotenv
from models import get_gemini_response, get_groq_response, get_gpt_response, get_kimi_response, get_meta_llama_response

load_dotenv()

def get_all_data():
    data_dict = {}
    
    try:
        # Placement Data
        placement_df = pd.read_csv('data/placement.csv')
        placement_df.columns = placement_df.columns.str.strip()
        columns_to_drop = ['Sr No', 'Registration Number', 'Name', 'Email']
        placement_df = placement_df.drop([col for col in columns_to_drop if col in placement_df.columns], axis=1, errors='ignore')
        data_dict['placement'] = placement_df
    except Exception as e:
        print(f"Error reading placement data: {e}")
        data_dict['placement'] = pd.DataFrame()

    try:
        # Committees Data
        committees_df = pd.read_csv('data/committees.csv')
        data_dict['committees'] = committees_df
    except Exception as e:
        print(f"Error reading committees data: {e}")
        data_dict['committees'] = pd.DataFrame()

    try:
        # Events Data
        events_df = pd.read_csv('data/events.csv')
        data_dict['events'] = events_df
    except Exception as e:
        print(f"Error reading events data: {e}")
        data_dict['events'] = pd.DataFrame()

    try:
        # Faculty Data
        faculty_df = pd.read_csv('data/faculty.csv')
        data_dict['faculty'] = faculty_df
    except Exception as e:
        print(f"Error reading faculty data: {e}")
        data_dict['faculty'] = pd.DataFrame()

    try:
        # University Department Data
        uni_dept_df = pd.read_csv('data/uni_dept.csv')
        data_dict['uni_dept'] = uni_dept_df
    except Exception as e:
        print(f"Error reading uni_dept data: {e}")
        data_dict['uni_dept'] = pd.DataFrame()
    
    return data_dict

def create_data_context(data_dict):
    context_parts = []
    
    # Placement Context
    placement_data = data_dict['placement']
    if not placement_data.empty:
        company_col = 'Company'
        role_col = 'Role'
        placement_type_col = 'Placement Type'
        class_col = 'Class'
        
        # Safely get column data with proper array checking
        companies = []
        if company_col in placement_data.columns:
            company_vals = placement_data[company_col].dropna().unique()[:10]
            companies = list(company_vals) if len(company_vals) > 0 else []
        
        roles = []
        if role_col in placement_data.columns:
            role_vals = placement_data[role_col].dropna().unique()[:10]
            roles = list(role_vals) if len(role_vals) > 0 else []
        
        placement_types = []
        if placement_type_col in placement_data.columns:
            type_vals = placement_data[placement_type_col].dropna().unique()
            placement_types = list(type_vals) if len(type_vals) > 0 else []
        
        classes = []
        if class_col in placement_data.columns:
            class_vals = placement_data[class_col].dropna().unique()
            classes = list(class_vals) if len(class_vals) > 0 else []
        
        placement_context = f"""
        PLACEMENT DATA:
        - Total Students Placed: {len(placement_data)}
        - Top Companies: {', '.join(companies) if len(companies) > 0 else 'Various leading companies'}
        - Various Roles: {', '.join(roles) if len(roles) > 0 else 'Diverse technical roles'}
        - Placement Types: {', '.join(placement_types) if len(placement_types) > 0 else 'FTE, Internship, PPO'}
        - Programs: {', '.join(classes) if len(classes) > 0 else 'MCA, MSc AIML'}
        """
        context_parts.append(placement_context)
    else:
        context_parts.append("PLACEMENT DATA: Excellent placement opportunities with leading IT companies.")
    
    # Committees Context
    committees_data = data_dict['committees']
    if not committees_data.empty and 'Name' in committees_data.columns and 'Description' in committees_data.columns:
        committees_list = []
        for _, row in committees_data.iterrows():
            if pd.notna(row['Name']) and pd.notna(row['Description']):
                committees_list.append(f"{row['Name']}: {row['Description'][:100]}...")
        if committees_list:
            committees_context = f"""
            COMMITTEES & CLUBS:
            {chr(10).join(committees_list)}
            """
            context_parts.append(committees_context)
        else:
            context_parts.append("COMMITTEES & CLUBS: Active student clubs like Labyrinth and specialized centers.")
    else:
        context_parts.append("COMMITTEES & CLUBS: Active student clubs like Labyrinth and specialized centers.")
    
    # Events Context
    events_data = data_dict['events']
    if not events_data.empty and 'Name' in events_data.columns and 'Description' in events_data.columns:
        events_list = []
        for _, row in events_data.iterrows():
            if pd.notna(row['Name']) and row['Name'].strip() and pd.notna(row['Description']):
                events_list.append(f"{row['Name']}: {row['Description'][:100]}...")
        if events_list:
            events_context = f"""
            EVENTS & FESTS:
            {chr(10).join(events_list)}
            """
            context_parts.append(events_context)
        else:
            context_parts.append("EVENTS & FESTS: Regular technical fests like Gateways, Xebit, and Revelations.")
    else:
        context_parts.append("EVENTS & FESTS: Regular technical fests like Gateways, Xebit, and Revelations.")
    
    # Faculty Context
    faculty_data = data_dict['faculty']
    if not faculty_data.empty and 'Name' in faculty_data.columns and 'Specialisation' in faculty_data.columns:
        faculty_count = len(faculty_data)
        specializations = []
        for spec_list in faculty_data['Specialisation'].dropna():
            specializations.extend([s.strip() for s in str(spec_list).split(',')])
        unique_specializations = list(set(specializations))[:15]
        
        faculty_context = f"""
        FACULTY & SPECIALIZATIONS:
        - Total Faculty Members: {faculty_count}
        - Key Specializations: {', '.join(unique_specializations) if len(unique_specializations) > 0 else 'AI, ML, Data Science, Cybersecurity'}
        """
        context_parts.append(faculty_context)
    else:
        context_parts.append("FACULTY & SPECIALIZATIONS: Experienced faculty with expertise in AI, Machine Learning, Data Science, and Cybersecurity.")
    
    # University Department Context
    uni_dept_data = data_dict['uni_dept']
    if not uni_dept_data.empty:
        # Safely extract data without assuming specific column names
        dept_info = []
        for col in uni_dept_data.columns:
            if len(uni_dept_data) > 0 and pd.notna(uni_dept_data[col].iloc[0]):
                dept_info.append(f"{col}: {uni_dept_data[col].iloc[0][:100]}...")
        
        if dept_info:
            uni_dept_context = f"""
            DEPARTMENT OVERVIEW:
            {chr(10).join(dept_info[:3])}  # Show first 3 items
            """
            context_parts.append(uni_dept_context)
        else:
            context_parts.append("DEPARTMENT OVERVIEW: Established in 1990, offering UG, PG and Research programs with excellence in computer science education.")
    else:
        context_parts.append("DEPARTMENT OVERVIEW: Established in 1990, offering UG, PG and Research programs with excellence in computer science education.")
    
    return '\n'.join(context_parts)

def create_prompt(user_input: str, model_type: str = "Google Gemini"):
    all_data = get_all_data()
    data_context = create_data_context(all_data)
    
    # Common strict instruction for all models
    strict_instruction = "STRICT: Answer in exactly 1-2 sentences only. No more than 2 sentences. Be concise, positive, and use plain text only."
    
    if model_type == "Groq AI":
        # Special prompt for Groq with web search capabilities
        template = f"""Context about Christ University Computer Science Department:
{data_context}

Question: {user_input}

{strict_instruction} Give a simple direct answer without any thinking process or additional explanations."""
    else:
        # Standard prompt for other models
        template = f"""You are a helpful chatbot for Christ University Computer Science Department.

Available Data:
{data_context}

Question: {user_input}

{strict_instruction}"""

    return template

def clean_markdown(text: str) -> str:
    """Remove markdown formatting from text"""
    if not text:
        return text
    
    # Remove common markdown patterns
    cleaned = text.replace('**', '').replace('*', '').replace('#', '')
    cleaned = cleaned.replace('__', '').replace('_', '')
    cleaned = cleaned.replace('```', '').replace('`', '')
    cleaned = cleaned.replace('[', '').replace(']', '')
    cleaned = cleaned.replace('(', '').replace(')', '')
    
    # Remove extra whitespace
    cleaned = ' '.join(cleaned.split())
    
    return cleaned.strip()

def enforce_sentence_limit(text: str, max_sentences: int = 2) -> str:
    """Enforce maximum sentence limit"""
    if not text:
        return text
    
    # Split into sentences using multiple delimiters
    import re
    sentences = re.split(r'[.!?]+', text)
    
    # Filter out empty sentences and strip whitespace
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if len(sentences) > max_sentences:
        # Take first max_sentences sentences
        limited_sentences = sentences[:max_sentences]
        # Join with periods and add final period
        result = '. '.join(limited_sentences) + '.'
        return result
    
    # Ensure proper sentence endings
    if sentences and not text.endswith(('.', '!', '?')):
        return text + '.'
    
    return text

def get_chatbot_response(user_input: str, model_type: str = "Google Gemini"):
    final_prompt = create_prompt(user_input, model_type)
    
    if model_type == "Google Gemini":
        response = get_gemini_response(final_prompt)
    
    elif model_type == "Groq AI":
        response = get_groq_response(final_prompt)
    
    elif model_type == "GPT-OSS":
        response = get_gpt_response(final_prompt)
    
    elif model_type == "Kimi AI":
        response = get_kimi_response(final_prompt)
    
    elif model_type == "Meta Llama":
        response = get_meta_llama_response(final_prompt)
    
    else:
        response = "Selected model not available."
    
    # Clean any markdown and enforce sentence limit
    cleaned_response = clean_markdown(response)
    final_response = enforce_sentence_limit(cleaned_response)
    
    return final_response