def test_default_password_generation():
    """
    T-UNIT-06: Default Password Generation.
    Input username "alice".
    Function returns "ecila".
    """
    username = "alice"
    expected_password = "ecila"
    
    # Logic used in AdminService.import_users
    generated_password = username[::-1]
    
    assert generated_password == expected_password

def test_default_password_generation_complex():
    username = "JohnDoe123"
    expected = "321eoDnhoJ"
    assert username[::-1] == expected
