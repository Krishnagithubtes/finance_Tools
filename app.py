from flask import Flask, request, jsonify, render_template
import requests

app = Flask(__name__)



@app.route('/')
def home():
    return render_template('index.html')

@app.route('/emi', methods=['GET'])
def calculate_emi():
    try:
        P = float(request.args.get('principal', 0))
        R = float(request.args.get('rate', 0))
        N = int(request.args.get('tenure_months', 1))
        
        if P <= 0:
            return jsonify({'error': 'Principal amount must be greater than 0'}), 400
        if R < 0:
            return jsonify({'error': 'Interest rate cannot be negative'}), 400
        if N <= 0:
            return jsonify({'error': 'Tenure must be greater than 0'}), 400
            
        monthly_rate = R / 12 / 100
        
        if monthly_rate == 0:
            emi = P / N
        else:
            emi = (P * monthly_rate * (1 + monthly_rate)**N) / ((1 + monthly_rate)**N - 1)
            
        return jsonify({'emi': round(emi, 2)})
    except ValueError:
        return jsonify({'error': 'Please enter valid numeric values'}), 400
    except Exception as e:
        return jsonify({'error': 'Calculation error occurred'}), 400

@app.route('/gst', methods=['GET'])
def calculate_gst():
    try:
        amount = float(request.args.get('amount', 0))
        rate = float(request.args.get('rate', 0))
        
        if amount < 0:
            return jsonify({'error': 'Amount cannot be negative'}), 400
        if rate < 0 or rate > 100:
            return jsonify({'error': 'GST rate must be between 0 and 100'}), 400
            
        gst = amount * rate / 100
        total = amount + gst
        
        return jsonify({
            'gst': round(gst, 2), 
            'total': round(total, 2),
            'base_amount': round(amount, 2)
        })
    except ValueError:
        return jsonify({'error': 'Please enter valid numeric values'}), 400
    except Exception as e:
        return jsonify({'error': 'Calculation error occurred'}), 400

@app.route('/fd', methods=['GET'])
def calculate_fd():
    try:
        P = float(request.args.get('principal', 0))
        R = float(request.args.get('rate', 0))
        T = float(request.args.get('time_years', 1))
        
        if P <= 0:
            return jsonify({'error': 'Principal amount must be greater than 0'}), 400
        if R < 0:
            return jsonify({'error': 'Interest rate cannot be negative'}), 400
        if T <= 0:
            return jsonify({'error': 'Time period must be greater than 0'}), 400
            
        annual_rate = R / 100
        maturity_amount = P * (1 + annual_rate)**T
        interest_earned = maturity_amount - P
        
        return jsonify({
            'maturity_amount': round(maturity_amount, 2),
            'interest_earned': round(interest_earned, 2),
            'principal': round(P, 2)
        })
    except ValueError:
        return jsonify({'error': 'Please enter valid numeric values'}), 400
    except Exception as e:
        return jsonify({'error': 'Calculation error occurred'}), 400

@app.route('/rd', methods=['GET'])
def calculate_rd():
    try:
        monthly = float(request.args.get('monthly', 0))
        rate = float(request.args.get('rate', 0))
        tenure_months = int(request.args.get('tenure_months', 1))
        
        if monthly <= 0:
            return jsonify({'error': 'Monthly amount must be greater than 0'}), 400
        if rate < 0:
            return jsonify({'error': 'Interest rate cannot be negative'}), 400
        if tenure_months <= 0:
            return jsonify({'error': 'Tenure must be greater than 0'}), 400
            
        monthly_rate = rate / 100 / 12
        total_invested = monthly * tenure_months
        
        if monthly_rate == 0:
            maturity = total_invested
        else:
            # RD formula: M = R * [((1+i)^n - 1) / i] * (1+i)
            maturity = monthly * (((1 + monthly_rate)**tenure_months - 1) / monthly_rate) * (1 + monthly_rate)
            
        interest_earned = maturity - total_invested
        
        return jsonify({
            'maturity_amount': round(maturity, 2),
            'total_invested': round(total_invested, 2),
            'interest_earned': round(interest_earned, 2)
        })
    except ValueError:
        return jsonify({'error': 'Please enter valid numeric values'}), 400
    except Exception as e:
        return jsonify({'error': 'Calculation error occurred'}), 400

@app.route('/currency', methods=['GET'])
def currency_converter():
    try:
        from_curr = request.args.get('from', 'USD').upper().strip()
        to_curr = request.args.get('to', 'INR').upper().strip()
        amount = float(request.args.get('amount', 1))
        
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than 0'}), 400
        if len(from_curr) != 3 or len(to_curr) != 3:
            return jsonify({'error': 'Currency codes must be 3 characters (e.g., USD, INR)'}), 400
            
        # Mock exchange rates for demo (replace with real API)
        exchange_rates = {
            'USD_INR': 83.25, 'INR_USD': 0.012,
            'USD_EUR': 0.85, 'EUR_USD': 1.18,
            'USD_GBP': 0.73, 'GBP_USD': 1.37,
            'EUR_INR': 97.94, 'INR_EUR': 0.010,
            'GBP_INR': 114.04, 'INR_GBP': 0.009
        }
        
        rate_key = f"{from_curr}_{to_curr}"
        
        if from_curr == to_curr:
            converted = amount
            rate = 1.0
        elif rate_key in exchange_rates:
            rate = exchange_rates[rate_key]
            converted = amount * rate
        else:
            # Try reverse rate
            reverse_key = f"{to_curr}_{from_curr}"
            if reverse_key in exchange_rates:
                rate = 1 / exchange_rates[reverse_key]
                converted = amount * rate
            else:
                return jsonify({'error': f'Exchange rate not available for {from_curr} to {to_curr}'}), 400
        
        return jsonify({
            'converted': round(converted, 2),
            'from_currency': from_curr,
            'to_currency': to_curr,
            'amount': amount,
            'exchange_rate': round(rate, 4)
        })
    except ValueError:
        return jsonify({'error': 'Please enter a valid amount'}), 400
    except Exception as e:
        return jsonify({'error': 'Currency conversion failed'}), 400

@app.route('/atm_finder', methods=['GET'])
def atm_finder():
    import random
    import hashlib
    
    location = request.args.get('location', 'Delhi').strip()
    
    if not location:
        return jsonify({'error': 'Please enter a location'}), 400
    
    # Create consistent results based on location
    location_hash = hashlib.md5(location.lower().encode()).hexdigest()
    random.seed(location_hash)
    
    # Bank names and their typical ATM locations
    banks = ['SBI', 'HDFC', 'ICICI', 'Axis Bank', 'PNB', 'Canara Bank', 'BOI', 'Union Bank', 'IDBI', 'Kotak Mahindra']
    
    # Location-specific landmarks and areas
    landmarks = {
        'delhi': ['Connaught Place', 'Karol Bagh', 'Lajpat Nagar', 'Rajouri Garden', 'Saket', 'Dwarka', 'Rohini'],
        'mumbai': ['Andheri', 'Bandra', 'Juhu', 'Colaba', 'Powai', 'Malad', 'Thane'],
        'bangalore': ['Koramangala', 'Indiranagar', 'Whitefield', 'Electronic City', 'Jayanagar', 'BTM Layout'],
        'chennai': ['T Nagar', 'Anna Nagar', 'Adyar', 'Velachery', 'Porur', 'OMR'],
        'kolkata': ['Park Street', 'Salt Lake', 'Howrah', 'Ballygunge', 'New Town', 'Gariahat'],
        'hyderabad': ['Banjara Hills', 'Jubilee Hills', 'Gachibowli', 'Kondapur', 'Secunderabad', 'Kukatpally'],
        'pune': ['Koregaon Park', 'Hinjewadi', 'Kothrud', 'Viman Nagar', 'Aundh', 'Wakad'],
        'ahmedabad': ['Satellite', 'Vastrapur', 'Bopal', 'Maninagar', 'Navrangpura', 'SG Highway']
    }
    
    # Get landmarks for the location
    location_lower = location.lower()
    city_landmarks = []
    
    for city, areas in landmarks.items():
        if city in location_lower or location_lower in city:
            city_landmarks = areas
            break
    
    if not city_landmarks:
        # Generic landmarks if city not found
        city_landmarks = ['Main Market', 'City Center', 'Railway Station', 'Bus Stand', 'Shopping Mall', 'Hospital Area']
    
    # Generate ATMs based on location
    num_atms = random.randint(5, 12)
    atms = []
    
    for i in range(num_atms):
        bank = random.choice(banks)
        landmark = random.choice(city_landmarks)
        distance = round(random.uniform(0.1, 3.5), 1)
        
        # Generate realistic address with more details
        street_types = ['Road', 'Street', 'Lane', 'Avenue', 'Circle', 'Complex']
        building_types = ['Mall', 'Plaza', 'Tower', 'Center', 'Market', 'Station']
        
        if random.random() > 0.5:
            address = f"{landmark} {random.choice(building_types)}, {random.choice(street_types)}, {location}"
        else:
            address = f"Near {landmark}, {random.choice(street_types)}, {location}"
        
        # Generate approximate coordinates (mock)
        base_lat = 28.6139 if 'delhi' in location_lower else 19.0760 if 'mumbai' in location_lower else 12.9716
        base_lng = 77.2090 if 'delhi' in location_lower else 72.8777 if 'mumbai' in location_lower else 77.5946
        
        lat = base_lat + random.uniform(-0.1, 0.1)
        lng = base_lng + random.uniform(-0.1, 0.1)
        
        # ATM status
        status = random.choices(['Active', 'Temporarily Closed', 'Under Maintenance'], weights=[85, 10, 5])[0]
        
        # Services available
        services = ['Cash Withdrawal', 'Balance Inquiry', 'Mini Statement']
        if random.random() > 0.3:
            services.append('Cash Deposit')
        if random.random() > 0.5:
            services.append('PIN Change')
        
        atm = {
            'name': f'{bank} ATM',
            'distance': f'{distance} km',
            'address': address,
            'status': status,
            'services': services,
            'available_24x7': random.choice([True, False]),
            'last_updated': 'Today',
            'coordinates': {'lat': round(lat, 6), 'lng': round(lng, 6)},
            'phone': f'+91 {random.randint(70000, 99999)}{random.randint(10000, 99999)}',
            'landmark': landmark
        }
        
        atms.append(atm)
    
    # Sort ATMs by distance
    atms.sort(key=lambda x: float(x['distance'].split()[0]))
    
    return jsonify({
        'center': location,
        'atms': atms,
        'total_found': len(atms),
        'search_radius': '5 km'
    })

@app.route('/sip', methods=['GET'])
def calculate_sip():
    try:
        monthly = float(request.args.get('monthly', 0))
        rate = float(request.args.get('rate', 0))
        years = int(request.args.get('years', 1))
        
        if monthly <= 0:
            return jsonify({'error': 'Monthly investment must be greater than 0'}), 400
        if rate < 0:
            return jsonify({'error': 'Expected return cannot be negative'}), 400
        if years <= 0:
            return jsonify({'error': 'Investment period must be greater than 0'}), 400
            
        monthly_rate = rate / 100 / 12
        months = years * 12
        invested = monthly * months
        
        if monthly_rate == 0:
            maturity = invested
        else:
            # SIP formula: FV = PMT * [((1+r)^n - 1) / r] * (1+r)
            maturity = monthly * (((1 + monthly_rate) ** months - 1) / monthly_rate) * (1 + monthly_rate)
            
        gains = maturity - invested
        
        return jsonify({
            'invested': round(invested, 2),
            'maturity': round(maturity, 2),
            'gains': round(gains, 2),
            'months': months
        })
    except ValueError:
        return jsonify({'error': 'Please enter valid numeric values'}), 400
    except Exception as e:
        return jsonify({'error': 'Calculation error occurred'}), 400

@app.route('/loan_eligibility', methods=['GET'])
def loan_eligibility():
    try:
        income = float(request.args.get('income', 0))
        existing_emi = float(request.args.get('existing_emi', 0))
        rate = float(request.args.get('rate', 0))
        tenure = int(request.args.get('tenure', 1))
        
        if income <= 0:
            return jsonify({'error': 'Monthly income must be greater than 0'}), 400
        if existing_emi < 0:
            return jsonify({'error': 'Existing EMI cannot be negative'}), 400
        if rate < 0:
            return jsonify({'error': 'Interest rate cannot be negative'}), 400
        if tenure <= 0:
            return jsonify({'error': 'Loan tenure must be greater than 0'}), 400
            
        # Maximum EMI should not exceed 60% of income
        max_allowable_emi = income * 0.6
        available_emi = max_allowable_emi - existing_emi
        
        if available_emi <= 0:
            return jsonify({
                'eligible_amount': 0,
                'max_emi': 0,
                'available_emi': 0,
                'status': 'Not Eligible - Existing EMIs too high',
                'debt_to_income_ratio': round((existing_emi / income) * 100, 2)
            })
            
        monthly_rate = rate / 12 / 100
        tenure_months = tenure * 12
        
        if monthly_rate == 0:
            eligible_amount = available_emi * tenure_months
        else:
            # Loan amount formula: P = EMI * [(1+r)^n - 1] / [r * (1+r)^n]
            eligible_amount = available_emi * ((1 + monthly_rate) ** tenure_months - 1) / (monthly_rate * (1 + monthly_rate) ** tenure_months)
        
        debt_to_income_ratio = ((existing_emi + available_emi) / income) * 100
        
        if debt_to_income_ratio > 60:
            status = 'Partially Eligible'
        elif eligible_amount >= 100000:
            status = 'Eligible'
        else:
            status = 'Low Eligibility'
            
        return jsonify({
            'eligible_amount': round(max(0, eligible_amount), 2),
            'max_emi': round(available_emi, 2),
            'available_emi': round(available_emi, 2),
            'status': status,
            'debt_to_income_ratio': round(debt_to_income_ratio, 2),
            'tenure_years': tenure
        })
    except ValueError:
        return jsonify({'error': 'Please enter valid numeric values'}), 400
    except Exception as e:
        return jsonify({'error': 'Calculation error occurred'}), 400



@app.route('/loan_compare', methods=['POST'])
def compare_loans():
    try:
        data = request.get_json()
        if not data or 'loans' not in data:
            return jsonify({'error': 'Please provide loan data in JSON format'}), 400
        
        loans = data['loans']
        if not loans or len(loans) < 2:
            return jsonify({'error': 'Please provide at least 2 loans for comparison'}), 400
        
        results = []
        for loan in loans:
            try:
                principal = float(loan.get('principal', 0))
                rate = float(loan.get('rate', 0))
                tenure = int(loan.get('tenure', 1))
                bank = loan.get('bank', 'Unknown Bank')
                
                if principal <= 0 or rate < 0 or tenure <= 0:
                    continue
                
                monthly_rate = rate / 12 / 100
                
                if monthly_rate == 0:
                    emi = principal / tenure
                else:
                    emi = (principal * monthly_rate * (1 + monthly_rate)**tenure) / ((1 + monthly_rate)**tenure - 1)
                
                total_payment = emi * tenure
                total_interest = total_payment - principal
                
                results.append({
                    'bank': bank,
                    'principal': round(principal, 2),
                    'rate': rate,
                    'tenure_months': tenure,
                    'emi': round(emi, 2),
                    'total_payment': round(total_payment, 2),
                    'total_interest': round(total_interest, 2),
                    'interest_percentage': round((total_interest / principal) * 100, 2)
                })
            except (ValueError, KeyError):
                continue
        
        if not results:
            return jsonify({'error': 'No valid loan data provided'}), 400
        
        # Sort by EMI (lowest first)
        results.sort(key=lambda x: x['emi'])
        
        # Add ranking
        for i, result in enumerate(results):
            result['rank'] = i + 1
            if i == 0:
                result['best_option'] = True
        
        return jsonify({
            'comparison_results': results,
            'total_loans_compared': len(results),
            'best_loan': results[0] if results else None
        })
        
    except Exception as e:
        return jsonify({'error': 'Error processing loan comparison'}), 500

@app.route('/bank_holidays', methods=['GET'])
def bank_holidays():
    try:
        year = request.args.get('year')
        month = request.args.get('month')
        
        if year:
            year = int(year)
        else:
            from datetime import datetime
            year = datetime.now().year
        
        # Comprehensive bank holidays database
        holidays_db = {
            2024: [
                {'date': '2024-01-26', 'name': 'Republic Day', 'type': 'National Holiday'},
                {'date': '2024-03-08', 'name': 'Holi', 'type': 'Festival'},
                {'date': '2024-03-29', 'name': 'Good Friday', 'type': 'Religious'},
                {'date': '2024-04-11', 'name': 'Eid ul-Fitr', 'type': 'Religious'},
                {'date': '2024-04-17', 'name': 'Ram Navami', 'type': 'Religious'},
                {'date': '2024-05-01', 'name': 'Labour Day', 'type': 'National Holiday'},
                {'date': '2024-08-15', 'name': 'Independence Day', 'type': 'National Holiday'},
                {'date': '2024-08-26', 'name': 'Janmashtami', 'type': 'Religious'},
                {'date': '2024-10-02', 'name': 'Gandhi Jayanti', 'type': 'National Holiday'},
                {'date': '2024-10-12', 'name': 'Dussehra', 'type': 'Festival'},
                {'date': '2024-11-01', 'name': 'Diwali', 'type': 'Festival'},
                {'date': '2024-11-15', 'name': 'Guru Nanak Jayanti', 'type': 'Religious'},
                {'date': '2024-12-25', 'name': 'Christmas', 'type': 'Religious'}
            ],
            2025: [
                {'date': '2025-01-01', 'name': 'New Year', 'type': 'National Holiday'},
                {'date': '2025-01-26', 'name': 'Republic Day', 'type': 'National Holiday'},
                {'date': '2025-03-14', 'name': 'Holi', 'type': 'Festival'},
                {'date': '2025-03-31', 'name': 'Eid ul-Fitr', 'type': 'Religious'},
                {'date': '2025-04-06', 'name': 'Ram Navami', 'type': 'Religious'},
                {'date': '2025-04-18', 'name': 'Good Friday', 'type': 'Religious'},
                {'date': '2025-05-01', 'name': 'Labour Day', 'type': 'National Holiday'},
                {'date': '2025-08-15', 'name': 'Independence Day', 'type': 'National Holiday'},
                {'date': '2025-08-16', 'name': 'Janmashtami', 'type': 'Religious'},
                {'date': '2025-10-02', 'name': 'Gandhi Jayanti', 'type': 'National Holiday'},
                {'date': '2025-10-22', 'name': 'Dussehra', 'type': 'Festival'},
                {'date': '2025-11-12', 'name': 'Diwali', 'type': 'Festival'},
                {'date': '2025-11-05', 'name': 'Guru Nanak Jayanti', 'type': 'Religious'},
                {'date': '2025-12-25', 'name': 'Christmas', 'type': 'Religious'}
            ],
            2026: [
                {'date': '2026-01-01', 'name': 'New Year', 'type': 'National Holiday'},
                {'date': '2026-01-26', 'name': 'Republic Day', 'type': 'National Holiday'},
                {'date': '2026-03-03', 'name': 'Holi', 'type': 'Festival'},
                {'date': '2026-03-20', 'name': 'Eid ul-Fitr', 'type': 'Religious'},
                {'date': '2026-04-03', 'name': 'Good Friday', 'type': 'Religious'},
                {'date': '2026-04-25', 'name': 'Ram Navami', 'type': 'Religious'},
                {'date': '2026-05-01', 'name': 'Labour Day', 'type': 'National Holiday'},
                {'date': '2026-08-15', 'name': 'Independence Day', 'type': 'National Holiday'},
                {'date': '2026-09-05', 'name': 'Janmashtami', 'type': 'Religious'},
                {'date': '2026-10-02', 'name': 'Gandhi Jayanti', 'type': 'National Holiday'},
                {'date': '2026-10-11', 'name': 'Dussehra', 'type': 'Festival'},
                {'date': '2026-11-01', 'name': 'Diwali', 'type': 'Festival'},
                {'date': '2026-11-24', 'name': 'Guru Nanak Jayanti', 'type': 'Religious'},
                {'date': '2026-12-25', 'name': 'Christmas', 'type': 'Religious'}
            ]
        }
        
        year_holidays = holidays_db.get(year, [])
        
        if month:
            month = int(month)
            year_holidays = [h for h in year_holidays if int(h['date'].split('-')[1]) == month]
        
        # Add day of week information
        from datetime import datetime
        for holiday in year_holidays:
            try:
                date_obj = datetime.strptime(holiday['date'], '%Y-%m-%d')
                holiday['day_of_week'] = date_obj.strftime('%A')
                holiday['formatted_date'] = date_obj.strftime('%d %B %Y')
            except:
                holiday['day_of_week'] = 'Unknown'
                holiday['formatted_date'] = holiday['date']
        
        return jsonify({
            'year': year,
            'month': month if month else 'All',
            'holidays': year_holidays,
            'total_holidays': len(year_holidays),
            'available_years': list(holidays_db.keys())
        })
        
    except ValueError:
        return jsonify({'error': 'Invalid year or month provided'}), 400
    except Exception as e:
        return jsonify({'error': 'Error fetching bank holidays'}), 500

@app.route('/credit_score_bank', methods=['POST'])
def credit_score_bank():
    import re
    import time
    import hashlib
    import random
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Please provide bank details in JSON format'}), 400
        
        # Extract bank details
        account_number = data.get('account_number', '').strip()
        pan_card = data.get('pan_card', '').strip().upper()
        mobile_number = data.get('mobile_number', '').strip()
        bank_name = data.get('bank_name', '').strip()
        
        # Validation
        if not account_number or len(account_number) < 9:
            return jsonify({'error': 'Please enter a valid account number (minimum 9 digits)'}), 400
        
        if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', pan_card):
            return jsonify({'error': 'Invalid PAN format. Use format: ABCDE1234F'}), 400
        
        if not re.match(r'^[6-9][0-9]{9}$', mobile_number):
            return jsonify({'error': 'Invalid mobile number. Use 10-digit Indian mobile number'}), 400
        
        if not bank_name:
            return jsonify({'error': 'Please enter bank name'}), 400
        
        # Simulate bank verification delay
        time.sleep(1.5)
        
        # Generate more frequent and varied data based on account details
        combined_hash = hashlib.md5(f"{account_number}{pan_card}{bank_name}".encode()).hexdigest()
        
        # Use different parts of hash for different randomization
        hash_int = int(combined_hash[:8], 16)
        random.seed(hash_int)
        
        # Bank verification status - very high success rate for demo
        verification_status = random.choices(
            ['Verified', 'Pending Verification', 'Additional Documents Required'],
            weights=[99.5, 0.3, 0.2]
        )[0]
        
        if verification_status != 'Verified':
            return jsonify({
                'error': f'Bank verification failed: {verification_status}',
                'verification_status': verification_status,
                'next_steps': 'Please contact your bank or provide additional documents'
            }), 400
        
        # Generate user profile from bank data
        first_names = {
            'A': ['Aarav', 'Arjun', 'Amit'], 'B': ['Bharat', 'Brijesh'], 'C': ['Chetan', 'Chirag'],
            'D': ['Deepak', 'Dhruv'], 'E': ['Eshan', 'Ekta'], 'F': ['Falgun', 'Faisal'],
            'G': ['Gaurav', 'Gopal'], 'H': ['Harsh', 'Hemant'], 'I': ['Ishaan', 'Isha'],
            'J': ['Jay', 'Jatin'], 'K': ['Kiran', 'Kaushal'], 'L': ['Lalit', 'Laxmi'],
            'M': ['Manish', 'Mohan'], 'N': ['Nirav', 'Nayan'], 'O': ['Om', 'Ojas'],
            'P': ['Priya', 'Pankaj'], 'Q': ['Qasim', 'Qadir'], 'R': ['Rajesh', 'Ravi'],
            'S': ['Suresh', 'Sanjay'], 'T': ['Tarun', 'Tushar'], 'U': ['Umesh', 'Usha'],
            'V': ['Vikram', 'Vishal'], 'W': ['Wasim', 'Waqar'], 'X': ['Xavier', 'Xenia'],
            'Y': ['Yash', 'Yogesh'], 'Z': ['Zain', 'Zara']
        }
        
        last_names = ['Sharma', 'Patel', 'Singh', 'Gupta', 'Kumar', 'Agarwal', 'Verma', 'Jain']
        
        first_letter = pan_card[0]
        first_name = random.choice(first_names.get(first_letter, ['Rajesh', 'Priya']))
        last_name = random.choice(last_names)
        full_name = f"{first_name} {last_name}"
        
        # Generate more varied credit scores based on multiple factors
        account_sum = sum(int(d) for d in account_number if d.isdigit())
        pan_sum = sum(ord(c) for c in pan_card if c.isalpha())
        mobile_sum = sum(int(d) for d in mobile_number if d.isdigit())
        
        # Multiple scoring factors for more variation
        base_factors = [
            (account_sum % 150) + 500,  # Account-based score
            (pan_sum % 120) + 480,     # PAN-based score
            (mobile_sum % 180) + 520,  # Mobile-based score
            (hash_int % 200) + 450     # Hash-based randomization
        ]
        
        # Weighted average of different factors
        base_score = sum(base_factors) / len(base_factors)
        
        # Bank-specific score adjustments with more variation
        bank_adjustments = {
            'State Bank of India': random.randint(20, 80),
            'HDFC Bank': random.randint(30, 90),
            'ICICI Bank': random.randint(25, 85),
            'Axis Bank': random.randint(15, 75),
            'Punjab National Bank': random.randint(10, 60),
            'Bank of India': random.randint(5, 55),
            'Canara Bank': random.randint(12, 65),
            'Union Bank of India': random.randint(8, 58),
            'Bank of Baroda': random.randint(18, 70),
            'Kotak Mahindra Bank': random.randint(35, 95)
        }
        
        bank_adjustment = bank_adjustments.get(bank_name, random.randint(10, 60))
        
        # Account age factor (longer accounts get bonus)
        account_age_bonus = random.randint(0, 40)
        
        # Final score calculation
        credit_score = int(base_score + bank_adjustment + account_age_bonus)
        credit_score = max(300, min(850, credit_score))
        
        # Add some randomness for same inputs at different times
        time_variation = random.randint(-15, 15)
        credit_score = max(300, min(850, credit_score + time_variation))
        
        # More varied account age based on multiple factors
        account_age = ((account_sum + pan_sum) % 15) + 1  # 1-15 years
        
        # Generate additional banking details with more variety
        account_types = ['Savings', 'Current', 'Salary', 'NRI', 'Student']
        account_type = random.choice(account_types)
        
        cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 
                 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow', 'Kanpur', 'Nagpur', 'Indore', 'Bhopal']
        branch_city = random.choice(cities)
        
        # More realistic credit history based on score
        if credit_score >= 750:
            credit_cards = random.randint(2, 6)
            loans_count = random.randint(1, 4)
            payment_history = random.choice(['Excellent', 'Excellent', 'Good'])
            credit_utilization = random.randint(10, 35)
        elif credit_score >= 650:
            credit_cards = random.randint(1, 4)
            loans_count = random.randint(0, 3)
            payment_history = random.choice(['Good', 'Good', 'Fair'])
            credit_utilization = random.randint(25, 55)
        else:
            credit_cards = random.randint(0, 2)
            loans_count = random.randint(0, 2)
            payment_history = random.choice(['Fair', 'Poor', 'Poor'])
            credit_utilization = random.randint(60, 90)
        
        # More detailed rating and personalized advice
        if credit_score >= 800:
            rating, emoji = 'Exceptional', '🎆'
            advice = f'Exceptional credit! You\'re in the top 10% of borrowers. Banks will compete for your business with premium rates and exclusive offers.'
        elif credit_score >= 750:
            rating, emoji = 'Excellent', '🌟'
            advice = f'Excellent credit profile! You qualify for the best rates on loans and credit cards. Consider premium banking services.'
        elif credit_score >= 700:
            rating, emoji = 'Good', '👍'
            advice = f'Good credit standing. You can access most financial products at competitive rates. Keep maintaining timely payments.'
        elif credit_score >= 650:
            rating, emoji = 'Fair', '⚠️'
            advice = f'Fair credit score. Focus on reducing credit utilization below 30% and ensure all payments are made on time.'
        elif credit_score >= 600:
            rating, emoji = 'Poor', '📉'
            advice = f'Credit needs improvement. Pay all bills on time, reduce outstanding debt, and avoid new credit applications.'
        else:
            rating, emoji = 'Very Poor', '❌'
            advice = f'Immediate action needed. Focus on clearing overdue payments and consider credit counseling services.'
        
        return jsonify({
            'verification_status': 'Verified',
            'user_name': full_name,
            'pan_card': pan_card,
            'account_number': account_number[-4:].rjust(len(account_number), '*'),  # Mask account number
            'bank_name': bank_name,
            'mobile_number': mobile_number[:2] + '*' * 6 + mobile_number[-2:],  # Mask mobile
            'account_type': account_type,
            'branch_city': branch_city,
            'account_age_years': account_age,
            'credit_score': credit_score,
            'rating': rating,
            'emoji': emoji,
            'advice': advice,
            'credit_details': {
                'payment_history': payment_history,
                'credit_utilization': f'{credit_utilization}%',
                'credit_cards': credit_cards,
                'active_loans': loans_count,
                'credit_mix': random.choice(['Excellent', 'Good', 'Average', 'Limited']) if loans_count > 0 and credit_cards > 0 else random.choice(['Average', 'Limited', 'Poor'])
            },
            'score_range': '300-850',
            'last_updated': 'December 2024',
            'bureau_source': random.choice(['CIBIL TransUnion', 'Experian', 'Equifax', 'CRIF High Mark']),
            'bank_verified': True
        })
        
    except Exception as e:
        return jsonify({'error': 'Error processing bank verification'}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5050))
    app.run(host='0.0.0.0', port=port, debug=False)