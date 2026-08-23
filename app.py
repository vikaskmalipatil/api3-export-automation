import os
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
import io

from config import Config
from data_manager import BUYERS_FILE, SENT_LOG_FILE
from validation.email_validator import validate_email, normalize_email
from search.search_manager import search_buyers
from email_classifier import classify_email_batch
from outreach.gmail_sender import send_campaign_email

app = Flask(__name__)
app.config.from_object(Config)
app.config['ASSETS_FOLDER'] = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'assets')
app.config['DATA_FOLDER'] = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data')

# Ensure directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['ASSETS_FOLDER'], exist_ok=True)
os.makedirs(app.config['DATA_FOLDER'], exist_ok=True)

def read_csv_safe(filepath, columns):
    if not os.path.exists(filepath):
        df = pd.DataFrame(columns=columns)
        df.to_csv(filepath, index=False)
        return df
    try:
        return pd.read_csv(filepath)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=columns)

BUYER_COLS = ['email_address', 'buyer_name', 'company_name', 'website', 'country', 'source_platform', 'category', 'validation_status', 'contacted']
LOG_COLS = ['email_address', 'status', 'timestamp', 'campaign', 'error']

@app.route('/')
def index():
    buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
    log_df = read_csv_safe(SENT_LOG_FILE, LOG_COLS)
    
    total_buyers = len(buyers_df)
    valid_emails = len(buyers_df[buyers_df['validation_status'] == 'Valid'])
    business_leads = len(buyers_df[buyers_df['category'] == 'BUSINESS'])
    individual_leads = len(buyers_df[buyers_df['category'] == 'INDIVIDUAL'])
    
    campaigns = log_df['campaign'].nunique() if not log_df.empty else 0
    emails_sent = len(log_df[log_df['status'] == 'Delivered'])
    
    return render_template('index.html',
                           total_buyers=total_buyers,
                           valid_emails=valid_emails,
                           business_leads=business_leads,
                           individual_leads=individual_leads,
                           campaigns=campaigns,
                           emails_sent=emails_sent)

@app.route('/search', methods=['GET', 'POST'])
def search_view():
    if request.method == 'POST':
        keyword = request.form.get('keyword', 'Singing Bowls')
        sources = request.form.getlist('sources')
        intent_keywords = request.form.get('intent_keywords', '')
        
        # 1. Buyer Discovery (Mock)
        results = search_buyers(keyword, sources, intent_keywords)
        
        buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
        existing_emails = set(buyers_df['email_address'].dropna().str.lower())
        
        new_records = []
        stats = {'found': len(results), 'emails': 0, 'valid': 0, 'duplicates': 0, 'new': 0}
        
        for r in results:
            email_raw = r.get('email')
            if not email_raw or email_raw == 'N/A':
                continue
            
            stats['emails'] += 1
            email = normalize_email(email_raw)
            is_valid = validate_email(email)
            validation_status = 'Valid' if is_valid else 'Invalid'
            
            if is_valid:
                stats['valid'] += 1
                if email in existing_emails:
                    stats['duplicates'] += 1
                else:
                    stats['new'] += 1
                    existing_emails.add(email)
                    new_records.append({
                        'email_address': email,
                        'buyer_name': r.get('buyer_name', 'N/A'),
                        'company_name': r.get('company_name', 'N/A'),
                        'website': r.get('website', 'N/A'),
                        'country': r.get('country', 'N/A'),
                        'source_platform': r.get('source_platform', 'Google'),
                        'category': 'Unclassified',
                        'validation_status': validation_status,
                        'contacted': 'No'
                    })
        
        if new_records:
            new_df = pd.DataFrame(new_records)
            buyers_df = pd.concat([buyers_df, new_df], ignore_index=True)
            buyers_df.to_csv(BUYERS_FILE, index=False)
            
        flash(f"Found: {stats['found']} | Emails: {stats['emails']} | Valid: {stats['valid']} | Duplicates skipped: {stats['duplicates']} | New buyers: {stats['new']}", 'success')
        return redirect(url_for('search_view'))
        
    buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
    buyers = buyers_df.to_dict('records')
    return render_template('search.html', buyers=buyers)

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    # Retained existing logic for backwards compatibility, but adapting to new DB structure
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'error')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'error')
            return redirect(request.url)
            
        if file and file.filename.endswith('.csv'):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            from utils import extract_emails_from_csv
            success, result = extract_emails_from_csv(filepath)
            if success:
                valid_emails = result
                buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
                existing = set(buyers_df['email_address'].dropna().str.lower())
                
                new_records = []
                for e in valid_emails:
                    e_norm = normalize_email(e)
                    if e_norm not in existing:
                        existing.add(e_norm)
                        new_records.append({
                            'email_address': e_norm,
                            'buyer_name': 'N/A', 'company_name': 'N/A', 'website': 'N/A',
                            'country': 'N/A', 'source_platform': 'Upload',
                            'category': 'Unclassified', 'validation_status': 'Valid', 'contacted': 'No'
                        })
                
                if new_records:
                    buyers_df = pd.concat([buyers_df, pd.DataFrame(new_records)], ignore_index=True)
                    buyers_df.to_csv(BUYERS_FILE, index=False)
                    
                flash(f'Successfully imported {len(new_records)} new unique emails.', 'success')
            else:
                flash(result, 'error')
            return redirect(url_for('upload'))
        else:
            flash('Invalid file type. Please upload a CSV file.', 'error')
    return render_template('upload.html')

@app.route('/classify', methods=['GET', 'POST'])
def classify():
    buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
    
    if request.method == 'POST':
        unclassified_idx = buyers_df[(buyers_df['category'] == 'Unclassified') & (buyers_df['validation_status'] == 'Valid')].index
        
        if len(unclassified_idx) == 0:
            flash('All valid emails are already classified.', 'info')
            return redirect(url_for('classify'))
            
        emails_to_classify = buyers_df.loc[unclassified_idx, 'email_address'].tolist()
        
        batch_size = 50
        classified_count = 0
        
        for i in range(0, len(emails_to_classify), batch_size):
            batch = emails_to_classify[i:i+batch_size]
            results = classify_email_batch(batch)
            
            for email, category in results.items():
                if category in ['BUSINESS', 'INDIVIDUAL']:
                    mask = buyers_df['email_address'] == email
                    buyers_df.loc[mask, 'category'] = category
                    classified_count += 1
                    
        buyers_df.to_csv(BUYERS_FILE, index=False)
        
        # Also write to separate CSVs as requested
        buyers_df[buyers_df['category'] == 'BUSINESS'].to_csv(os.path.join(app.config['DATA_FOLDER'], 'business_emails.csv'), index=False)
        buyers_df[buyers_df['category'] == 'INDIVIDUAL'].to_csv(os.path.join(app.config['DATA_FOLDER'], 'individual_emails.csv'), index=False)
        
        mode = "Live Gemini" if app.config['GEMINI_API_KEY'] else "Demo Classification"
        flash(f'[{mode}] Successfully classified {classified_count} emails.', 'success')
        return redirect(url_for('classify'))
        
    buyers = buyers_df.to_dict('records')
    return render_template('classify.html', emails=buyers, api_key_exists=bool(app.config['GEMINI_API_KEY']))

@app.route('/classify/export')
def export_classified():
    return send_file(BUYERS_FILE, mimetype='text/csv', as_attachment=True, download_name='classified_emails.csv')

@app.route('/send', methods=['GET', 'POST'])
def send_campaign_route():
    if request.method == 'POST':
        subject = request.form.get('subject')
        audience = request.form.get('audience')
        content = request.form.get('content')
        mode = request.form.get('mode', 'demo')
        attachment = request.files.get('attachment')
        
        if not subject or not content or not audience:
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('send_campaign_route'))
            
        attachment_path = os.path.join(app.config['ASSETS_FOLDER'], 'company_presentation.pdf')
        if attachment and attachment.filename != '':
            filename = secure_filename(attachment.filename)
            attachment_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            attachment.save(attachment_path)
            
        buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
        log_df = read_csv_safe(SENT_LOG_FILE, LOG_COLS)
        
        if audience == 'All':
            target_df = buyers_df[buyers_df['validation_status'] == 'Valid']
        elif audience == 'Business':
            target_df = buyers_df[(buyers_df['validation_status'] == 'Valid') & (buyers_df['category'] == 'BUSINESS')]
        elif audience == 'Individual':
            target_df = buyers_df[(buyers_df['validation_status'] == 'Valid') & (buyers_df['category'] == 'INDIVIDUAL')]
        else:
            target_df = pd.DataFrame()
            
        if target_df.empty:
            flash('No valid recipients found for the selected audience.', 'error')
            return redirect(url_for('send_campaign_route'))
            
        # Duplicate Prevention / Previously Contacted check
        contacted_emails = set(log_df[log_df['status'] == 'Delivered']['email_address'].str.lower()) if not log_df.empty else set()
        
        target_df['email_norm'] = target_df['email_address'].str.lower()
        new_recipients_df = target_df[~target_df['email_norm'].isin(contacted_emails)]
        
        skipped_count = len(target_df) - len(new_recipients_df)
        
        if new_recipients_df.empty:
            flash(f'All {len(target_df)} recipients were already contacted previously. Campaign aborted.', 'info')
            return redirect(url_for('send_campaign_route'))
            
        sent_count = 0
        failed_count = 0
        new_logs = []
        
        campaign_name = subject
        is_demo = (mode == 'demo')
        
        for _, row in new_recipients_df.iterrows():
            email = row['email_address']
            name = row['buyer_name']
            company = row['company_name']
            
            success, error = send_campaign_email(email, name, company, subject, content, attachment_path, app.config, demo_mode=is_demo)
            
            status = 'Delivered' if success else 'Failed'
            new_logs.append({
                'email_address': email,
                'status': status,
                'timestamp': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
                'campaign': campaign_name,
                'error': error if error else ''
            })
            
            if success:
                sent_count += 1
                # Update buyers.csv contacted status
                mask = buyers_df['email_address'].str.lower() == email.lower()
                buyers_df.loc[mask, 'contacted'] = 'Yes'
            else:
                failed_count += 1
                
        # Save logs
        log_df = pd.concat([log_df, pd.DataFrame(new_logs)], ignore_index=True)
        log_df.to_csv(SENT_LOG_FILE, index=False)
        buyers_df.to_csv(BUYERS_FILE, index=False)
        
        mode_text = "[DEMO MODE]" if is_demo else "[LIVE MODE]"
        flash(f'{mode_text} Campaign sent successfully to {sent_count} recipients. {failed_count} failed. {skipped_count} previously contacted buyers were skipped.', 'success')
            
        return redirect(url_for('report'))
        
    return render_template('send_mail.html')

@app.route('/report')
def report():
    buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
    log_df = read_csv_safe(SENT_LOG_FILE, LOG_COLS)
    
    total_buyers = len(buyers_df)
    valid_emails = len(buyers_df[buyers_df['validation_status'] == 'Valid'])
    business_leads = len(buyers_df[buyers_df['category'] == 'BUSINESS'])
    individual_leads = len(buyers_df[buyers_df['category'] == 'INDIVIDUAL'])
    
    contacted = len(log_df[log_df['status'] == 'Delivered']['email_address'].unique()) if not log_df.empty else 0
    new_recipients = valid_emails - contacted if valid_emails > contacted else 0
    
    sent = len(log_df[log_df['status'] == 'Delivered']) if not log_df.empty else 0
    failed = len(log_df[log_df['status'] == 'Failed']) if not log_df.empty else 0
    skipped = contacted # simplistic mapping
    
    success_rate = 0
    total_attempts = sent + failed
    if total_attempts > 0:
        success_rate = round((sent / total_attempts) * 100, 1)
        
    stats = {
        'total': total_buyers,
        'valid': valid_emails,
        'business': business_leads,
        'individual': individual_leads,
        'contacted': contacted,
        'new_recipients': new_recipients,
        'sent': sent,
        'failed': failed,
        'skipped': skipped,
        'success_rate': success_rate
    }
    
    latest_campaign = None
    recipients = []
    if not log_df.empty:
        latest_campaign = {'subject': log_df.iloc[-1]['campaign'], 'created_at': log_df.iloc[-1]['timestamp'], 'target_audience': 'Mixed'}
        recipients = log_df.to_dict('records')[-50:] # display last 50 for performance
        recipients.reverse()
        
    return render_template('report.html', latest_campaign=latest_campaign, stats=stats, recipients=recipients)

@app.route('/report/download')
def download_report():
    buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
    log_df = read_csv_safe(SENT_LOG_FILE, LOG_COLS)
    
    # Merge for a comprehensive report
    if not log_df.empty and not buyers_df.empty:
        merged = pd.merge(log_df, buyers_df, on='email_address', how='left')
    else:
        merged = log_df
        
    output = io.StringIO()
    merged.to_csv(output, index=False)
    output.seek(0)
    
    return send_file(io.BytesIO(output.getvalue().encode('utf-8')),
                     mimetype='text/csv',
                     as_attachment=True,
                     download_name=f'full_campaign_report.csv')

@app.route('/delete/<path:email>')
def delete_buyer(email):
    buyers_df = read_csv_safe(BUYERS_FILE, BUYER_COLS)
    
    # Filter out the email (case insensitive)
    buyers_df = buyers_df[buyers_df['email_address'].str.lower() != email.lower()]
    buyers_df.to_csv(BUYERS_FILE, index=False)
    
    flash(f'Buyer with email {email} has been removed.', 'success')
    return redirect(request.referrer or url_for('search_view'))

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        flash('Settings updated! (In a real app this would save to DB/.env)', 'success')
        return redirect(url_for('settings'))
    return render_template('settings.html', config=app.config)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
