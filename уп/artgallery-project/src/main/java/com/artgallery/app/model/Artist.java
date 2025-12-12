package com.artgallery.app.model;
import javax.persistence.*;

@Entity
@Table(name = "artists")
public class Artist {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long artistId;
    private String name;
    @Column(length=2000)
    private String bio;
    public Artist() {}
    public Artist(Long id, String name, String bio){ this.artistId=id; this.name=name; this.bio=bio; }
    public Long getArtistId(){ return artistId; }
    public String getName(){ return name; }
    public String getBio(){ return bio; }
    public void setName(String n){ this.name=n; }
    public void setBio(String b){ this.bio=b; }
}
