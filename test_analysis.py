import requests
import time

# Test the analysis process
def test_analysis():
    base_url = "http://localhost:8000"
    
    # First, let's check if the backend is running
    try:
        response = requests.get(f"{base_url}/health")
        print(f"Health check: {response.status_code}")
        if response.status_code != 200:
            print("Backend is not running properly")
            return
    except Exception as e:
        print(f"Could not connect to backend: {e}")
        return
    
    # Create an analysis
    analysis_data = {
        "image_url": "https://via.placeholder.com/800x600.png",
        "device_type": "desktop",
        "ui_type": "webpage"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/analyze",
            json=analysis_data,
            headers={"Authorization": "Bearer test_key"}
        )
        print(f"Create analysis response: {response.status_code}")
        if response.status_code != 200:
            print(f"Failed to create analysis: {response.text}")
            return
            
        analysis_result = response.json()
        analysis_id = analysis_result["analysis_id"]
        print(f"Created analysis with ID: {analysis_id}")
        
        # Poll for results
        max_attempts = 20
        attempt = 0
        
        while attempt < max_attempts:
            attempt += 1
            print(f"Polling attempt {attempt}...")
            
            try:
                response = requests.get(
                    f"{base_url}/api/v1/analyze/{analysis_id}",
                    headers={"Authorization": "Bearer test_key"}
                )
                
                print(f"Get analysis response: {response.status_code}")
                
                if response.status_code == 200:
                    print("Analysis completed successfully!")
                    print(response.json())
                    return
                elif response.status_code == 202:
                    print("Analysis still processing...")
                elif response.status_code == 404:
                    print("Analysis not found")
                else:
                    print(f"Unexpected response: {response.status_code} - {response.text}")
                    
            except Exception as e:
                print(f"Error polling for results: {e}")
                
            time.sleep(3)  # Wait 3 seconds between polls
            
        print("Analysis did not complete within the expected time")
        
    except Exception as e:
        print(f"Error creating analysis: {e}")

if __name__ == "__main__":
    test_analysis()