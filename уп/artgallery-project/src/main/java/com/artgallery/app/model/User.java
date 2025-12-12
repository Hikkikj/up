package com.artgallery.app.model;
import javax.persistence.*;

@Entity
@Table(name = "users")
public class User {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long userId;
    private String username;
    private String password;
    private String role;
    private String fullName;
    public User() {}
    public User(Long id, String username, String password, String role, String fullName) {
        this.userId = id; this.username = username; this.password = password; this.role = role; this.fullName = fullName;
    }
    public Long getUserId(){ return userId; }
    public String getUsername(){ return username; }
    public String getPassword(){ return password; }
    public String getRole(){ return role; }
    public String getFullName(){ return fullName; }
    public void setUsername(String u){ this.username = u; }
    public void setPassword(String p){ this.password = p; }
    public void setRole(String r){ this.role = r; }
    public void setFullName(String f){ this.fullName = f; }
}
