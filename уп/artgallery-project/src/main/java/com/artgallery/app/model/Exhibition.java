package com.artgallery.app.model;
import javax.persistence.*;

@Entity
@Table(name = "exhibitions")
public class Exhibition {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long exhibitionId;
    private String name;
    private String startDate;
    private String endDate;
    private String location;
    public Exhibition() {}
    public Exhibition(Long id, String name, String startDate, String endDate, String location){
        this.exhibitionId=id; this.name=name; this.startDate=startDate; this.endDate=endDate; this.location=location;
    }
    public Long getExhibitionId(){ return exhibitionId; }
    public String getName(){ return name; }
    public String getStartDate(){ return startDate; }
    public String getEndDate(){ return endDate; }
    public String getLocation(){ return location; }
    public void setName(String n){ this.name=n; }
    public void setStartDate(String s){ this.startDate=s; }
    public void setEndDate(String e){ this.endDate=e; }
    public void setLocation(String l){ this.location=l; }
}
